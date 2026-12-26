"""Local evidence-driven review journal. The plugin retains role and quality authority."""

import argparse
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from file_lock import file_lock


SCHEMA = 'sciric.edrp.v1'
KINDS = {'product', 'evidence', 'verification', 'rebuttal', 'deferral', 'clarification', 'hold'}
IDENTIFIER = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    return isinstance(value, str) and bool(value.strip())


def identity(value):
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode()).hexdigest()


def read(path):
    with path.open(encoding='utf-8') as stream:
        return json.load(stream)


def checked_file(root, relative):
    require(label(relative), 'Evidence path is required')
    root = Path(root).resolve(strict=True)
    path = Path(relative)
    require(not path.is_absolute() and '..' not in path.parts, 'Evidence must be workspace-local')
    target = (root / path).resolve(strict=True)
    require(target.is_relative_to(root) and target.is_file(), 'Evidence is outside the workspace or is not a file')
    return target


def reference(root, relative):
    path = checked_file(root, relative)
    with path.open('rb') as stream:
        sha256 = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'path': relative, 'sha256': sha256}


def verify_ref(root, ref):
    require(isinstance(ref, dict) and reference(root, ref.get('path'))['sha256'] == ref.get('sha256'),
            'Evidence hash does not match: ' + str(ref))


def artifact(root, ref):
    verify_ref(root, ref)
    require(identity(ref.get('id')) and identity(ref.get('version')), 'Artifact ID and version are required')
    return ref


def journal_lock(path):
    return file_lock(path.with_suffix('.lock'))


def store(path, journal):
    stream = tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                         dir=path.parent, delete=False)
    tmp = Path(stream.name)
    try:
        with stream:
            json.dump(journal, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


class ReviewJournal:
    def __init__(self, root, policy):
        self.root = Path(root).resolve(strict=True)
        self.gates = policy['gates']
        self.reviewers = policy['reviewers']
        self.specialists = policy['specialists']
        self.deferrable = policy.get('deferrable_components', [])
        require(isinstance(self.gates, list) and self.gates and all(map(identity, self.gates)) and
                len(set(self.gates)) == len(self.gates), 'Require unique ordered quality gates')
        require(isinstance(self.reviewers, list) and self.reviewers and all(map(identity, self.reviewers)) and
                isinstance(self.specialists, dict) and self.specialists and
                all(identity(k) and isinstance(v, list) and v and all(map(identity, v))
                    for k, v in self.specialists.items()), 'Require authorized reviewers and specialist roles')
        require(isinstance(self.deferrable, list) and all(map(label, self.deferrable)),
                'Deferral policy must name permitted components')
        self.findings = {}
        self.packets = {}
        self.verified = {}
        self.passed = {}

    def apply(self, event):
        handlers = {'finding': self.add_finding, 'assign': self.assign, 'submit': self.submit,
                    'verify': self.verify, 'recheck': self.recheck, 'rereview': self.rereview, 'pass': self.record_pass}
        require(isinstance(event, dict) and event.get('type') in handlers, 'Unknown review event')
        handlers[event['type']](event)
        if event['type'] in {'finding', 'assign', 'submit', 'verify', 'recheck'}:
            self.findings[event['id']]['history'].append(event)

    def add_finding(self, event):
        require(identity(event.get('id')) and event['id'] not in self.findings, 'Finding ID must be unique')
        require(identity(event.get('round')) and event.get('reviewer') in self.reviewers and
                event.get('gate') in self.gates and type(event.get('blocking')) is bool and
                event.get('severity') in {'critical', 'major', 'minor', 'advisory'} and
                all(label(event.get(key)) for key in ('wording', 'component', 'required_action', 'acceptance')),
                'Finding requires exact wording, scope, ownership, severity and acceptance evidence')
        require(event['severity'] not in {'critical', 'major'} or event['blocking'],
                'Critical and major findings must block')
        artifact(self.root, event['reviewed'])
        verify_ref(self.root, event['source'])
        if 'text_pointer' in event:
            node = read(checked_file(self.root, event['source']['path']))
            for key in event['text_pointer']:
                node = node[key]
            require(isinstance(node, str) and event['wording'] in node,
                    'The recorded wording does not match the source review')
        self.findings[event['id']] = {'finding': event, 'status': 'OPEN', 'history': []}
        opened_gate = self.gates.index(event['gate'])
        self.passed = {gate: pass_event for gate, pass_event in self.passed.items()
                       if self.gates.index(gate) < opened_gate}

    def assign(self, event):
        row = self.findings[event['id']]
        finding = row['finding']
        require(row['status'] in {'OPEN', 'UNRESOLVED', 'HOLD', 'ASSIGNED', 'DEFERRED'},
                'Cannot assign a finding with pending or closed work')
        require(event.get('finding_sha256') == fingerprint(finding) and
                event.get('wording') == finding['wording'] and event.get('acceptance') == finding['acceptance'],
                'Assignment must consume the actual finding and acceptance condition')
        kind = event.get('kind')
        assignee = event.get('assignee')
        require(kind in KINDS and assignee in self.specialists.get(event.get('role'), []) and
                label(event.get('task')) and event['task'] != finding['wording'],
                'Assign a concrete finding-specific task to an authorized specialist')
        row.update(status='ASSIGNED', assignment=event)

    def submit(self, event):
        row = self.findings[event['id']]
        finding = row['finding']
        assignment = row.get('assignment', {})
        require(row['status'] == 'ASSIGNED' and event.get('actor') == assignment.get('assignee') and
                event.get('assignment_sha256') == fingerprint(assignment),
                'Revision did not consume the active assignment')
        require(event.get('before') == finding['reviewed'], 'Stale revision: before artifact is not the reviewed version')
        before, after = (artifact(self.root, event[key]) for key in ('before', 'after'))
        kind = event.get('kind')
        require(kind == assignment['kind'] and before['id'] == after['id'] and
                event.get('component') == finding['component'] and label(event.get('explanation')),
                'Outcome does not address the assigned component or action')
        refs = event.get('evidence', [])
        require(isinstance(refs, list), 'Evidence must be a list of intact references')
        for ref in refs:
            verify_ref(self.root, ref)
        current = {finding['source']['sha256'], before['sha256']}
        current.update(ref['sha256'] for item in row['history'] if item['type'] == 'submit'
                       for ref in item.get('evidence', []))
        fresh = {ref['sha256'] for ref in refs} - current
        changed = before['sha256'] != after['sha256']
        if kind == 'product':
            require(changed and before['version'] != after['version'] and fresh,
                    'Product correction requires a new version and new component evidence')
        elif kind in {'evidence', 'verification', 'rebuttal'}:
            require(not changed and fresh, 'Unchanged artifact requires new finding-specific evidence')
        elif kind == 'deferral':
            destination = event.get('destination_gate')
            require(not changed and finding['component'] in self.deferrable and destination in self.gates and
                    self.gates.index(destination) > self.gates.index(finding['gate']) and
                    event.get('responsible_role') in self.specialists and
                    event.get('responsible_actor') in self.specialists[event['responsible_role']] and
                    all(label(event.get(key)) for key in ('verification', 'acceptance')),
                    'Deferral requires policy authority, a later gate, named responsibility and verification')
        else:
            require(not changed, 'Clarification and HOLD cannot change the product')
        status = {'product': 'REVISION_SUBMITTED', 'evidence': 'EVIDENCE_SUBMITTED',
                  'verification': 'EVIDENCE_SUBMITTED', 'rebuttal': 'REBUTTAL_SUBMITTED',
                  'deferral': 'DEFERRAL_SUBMITTED', 'hold': 'HOLD', 'clarification': 'UNRESOLVED'}[kind]
        row.update(status=status, submission=event)

    def verify(self, event):
        row = self.findings[event['id']]
        submission = row.get('submission', {})
        finding = row['finding']
        require(row['status'] in {'REVISION_SUBMITTED', 'EVIDENCE_SUBMITTED', 'REBUTTAL_SUBMITTED',
                                  'DEFERRAL_SUBMITTED'}, 'Finding has no disposition to verify')
        require(event.get('verifier') in self.reviewers and event['verifier'] != submission.get('actor') and
                event.get('submission_sha256') == fingerprint(submission) and
                event.get('component') == finding['component'] and label(event.get('observation')) and
                event.get('acceptance') == finding['acceptance'],
                'Independent verification must bind this submission, component and acceptance criterion')
        verify_ref(self.root, event['proof'])
        require(event['proof']['sha256'] not in {finding['source']['sha256'], submission['before']['sha256']},
                'Original evidence cannot verify its own correction')
        outcome = event.get('outcome')
        require(outcome in {'reject', 'close', 'defer'} and
                (outcome == 'reject' or (outcome == 'defer') == (submission['kind'] == 'deferral')),
                'Verification disposition does not match the submission')
        if outcome == 'defer':
            row.update(status='DEFERRED', deferral=submission)
        elif outcome == 'close':
            row['status'] = 'VERIFIED_CLOSED'
            self.verified[event['id']] = submission['after']
        else:
            row['status'] = 'UNRESOLVED'

    def recheck(self, event):
        row = self.findings[event['id']]
        prior = self.verified.get(event['id'])
        require(row['status'] == 'VERIFIED_CLOSED' and prior is not None and event.get('before') == prior and
                event.get('verifier') in self.reviewers and event['verifier'] != row['submission']['actor'] and
                event.get('component') == row['finding']['component'] and label(event.get('observation')),
                'Carry-forward needs an independent regression check of the verified finding')
        candidate = artifact(self.root, event['after'])
        require(candidate['id'] == prior['id'] and candidate != prior, 'Recheck must identify the new revision')
        verify_ref(self.root, event['proof'])
        require(event['proof']['sha256'] not in {ref['sha256'] for ref in
                [row['finding']['source'], *[old['proof'] for old in row['history'] if 'proof' in old]]},
                'Recheck must provide fresh evidence for the new revision')
        self.verified[event['id']] = candidate

    def projection(self, ids):
        require(isinstance(ids, list) and ids and len(set(ids)) == len(ids), 'Name the targeted findings once')
        results = []
        for key in sorted(ids):
            row = self.findings[key]
            require(row['status'] in {'REVISION_SUBMITTED', 'EVIDENCE_SUBMITTED', 'REBUTTAL_SUBMITTED',
                                     'DEFERRAL_SUBMITTED', 'DEFERRED', 'VERIFIED_CLOSED'},
                    'No progress for finding ' + key)
            results.append({part: row[part] for part in ('finding', 'assignment', 'submission', 'status')})
        return results

    def rereview(self, event):
        findings = self.projection(event['findings'])
        require(label(event.get('regression_check')), 'Name the domain regression check')
        # A repeated local input remains a repeat even if a caller changes the request label.
        signature = fingerprint([{k: item[k] for k in ('finding', 'submission')} for item in findings])
        if signature in self.packets:
            require(event.get('independent_reviewer') in self.reviewers and
                    all(event['independent_reviewer'] != item['submission']['actor'] for item in findings) and
                    label(event.get('justification')) and label(event.get('expected_information')),
                    'Repeated review packet without justified independent work')
            proof = event.get('new_basis')
            verify_ref(self.root, proof)
            require(proof['sha256'] not in self.packets[signature] and
                    all(proof['sha256'] not in {item['finding']['source']['sha256'],
                                               *[ref['sha256'] for ref in item['submission'].get('evidence', [])]}
                        for item in findings), 'Repeat requires new justification evidence')
            self.packets[signature].add(proof['sha256'])
        else:
            self.packets[signature] = set()

    def gate(self, gate, candidates):
        require(gate in self.gates and isinstance(candidates, list) and candidates, 'Name the gate and candidate artifacts')
        active = {}
        for candidate in candidates:
            artifact(self.root, candidate)
            require(candidate['id'] not in active, 'Duplicate candidate artifact ID')
            active[candidate['id']] = candidate
        blocked = []
        for key, row in self.findings.items():
            found = row['finding']
            if not found['blocking'] or self.gates.index(gate) < self.gates.index(found['gate']):
                continue
            if row['status'] == 'VERIFIED_CLOSED' and active.get(found['reviewed']['id']) == self.verified[key]:
                continue
            deferred = row.get('deferral')
            if (row['status'] == 'DEFERRED' and deferred and
                    self.gates.index(gate) < self.gates.index(deferred['destination_gate']) and
                    active.get(found['reviewed']['id']) == deferred['after']):
                continue
            blocked.append(key)
        require(not blocked, 'EDRP gate blocked by unresolved or stale findings: ' + ', '.join(blocked))

    def record_pass(self, event):
        require(event.get('reviewer') in self.reviewers, 'Gate requires an authorized reviewer')
        verify_ref(self.root, event['proof'])
        self.gate(event['gate'], event['artifacts'])
        self.passed[event['gate']] = event


def from_file(root, path):
    document = read(path)
    require(document.get('schema') == SCHEMA, 'Unsupported EDRP journal version')
    journal = ReviewJournal(root, document['policy'])
    for event in document['events']:
        journal.apply(event)
    return journal


def require_gate(root, journal_path, gate, artifact_hashes, *, finding_ids=(), require_findings=False):
    """Called at a plugin acceptance boundary after its independent domain checks."""
    root = Path(root).resolve(strict=True)
    journal = from_file(root, checked_file(root, str(journal_path)))
    require(set(finding_ids) <= journal.findings.keys() and (journal.findings or not require_findings),
            'Review findings are missing from the correction journal')
    decision = journal.passed.get(gate)
    hashes = {artifact_hashes} if isinstance(artifact_hashes, str) else set(artifact_hashes)
    require(decision is not None and hashes and hashes <= {row['sha256'] for row in decision['artifacts']},
            f'An evidence-bound {gate} acceptance for this exact candidate is required')
    journal.gate(gate, decision['artifacts'])


def require_progress(root, journal_path, finding_ids, *, before_sha=None, after_sha=None):
    root = Path(root).resolve(strict=True)
    journal = from_file(root, checked_file(root, str(journal_path)))
    findings = journal.projection(list(finding_ids))
    for row in findings:
        submission = row['submission']
        require(before_sha is None or before_sha == submission['before']['sha256'],
                'Progress references a stale reviewed candidate')
        require(after_sha is None or after_sha == submission['after']['sha256'],
                'Progress references a different result')
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['init', 'append', 'inspect', 'packet', 'gate'])
    parser.add_argument('journal')
    parser.add_argument('input', nargs='?')
    parser.add_argument('--root', type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    relative = Path(args.journal)
    require(not relative.is_absolute() and '..' not in relative.parts, 'Journal must be workspace-local')
    path = (root / relative).resolve()
    require(path.is_relative_to(root), 'Journal escapes the workspace')
    if args.operation in {'inspect', 'packet', 'gate'}:
        journal = from_file(root, path)
        if args.operation == 'gate':
            decision = read(checked_file(root, args.input))
            journal.gate(decision['gate'], decision['artifacts'])
        else:
            output = journal.projection(read(checked_file(root, args.input))) if args.operation == 'packet' else journal.findings
            print(json.dumps(output, ensure_ascii=False, indent=2))
        return
    value = read(checked_file(root, args.input))
    with journal_lock(path):
        if args.operation == 'init':
            require(not path.exists(), 'EDRP journal already exists')
            ReviewJournal(root, value)
            store(path, {'schema': SCHEMA, 'policy': value, 'events': []})
        else:
            journal = from_file(root, path)
            journal.apply(value)
            document = read(path)
            document['events'].append(value)
            store(path, document)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(str(error)) from None
