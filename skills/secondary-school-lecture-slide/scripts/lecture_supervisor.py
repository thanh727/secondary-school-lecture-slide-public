"""Run the Lecture Plugin's local evidence-bound PLAN and FINAL review workflow."""

import argparse
import json
from pathlib import Path

import edrp


MODALITIES = {
    'source-visual': 'visual',
    'curriculum': 'curriculum',
    'subject': 'subject',
    'narration': 'narration',
    'projection': 'visual',
    'animation': 'animation',
    'technical': 'technical',
    'approval': 'owner',
}
GATES = ('PLAN', 'FINAL')


class Supervisor:
    """Keep the host checkpoint and EDRP event journal in one atomic document."""

    def __init__(self, workspace, journal):
        self.root = Path(workspace).resolve(strict=True)
        self.path = (self.root / journal).resolve()
        edrp.require(not Path(journal).is_absolute() and self.path.is_relative_to(self.root),
                     'Review journal must be a workspace-local path')

    def initialize(self, policy):
        edrp.require(list(GATES) == policy.get('gates'), 'Lecture uses PLAN and FINAL gates')
        edrp.require(set(policy['specialists']) <= set(MODALITIES.values()), 'Unknown Lecture specialist role')
        edrp.require(not set(policy['reviewers']).intersection(
            actor for members in policy['specialists'].values() for actor in members),
            'Independent Lecture reviewers may not be assigned production work on this case')
        edrp.ReviewJournal(self.root, policy)
        with edrp.journal_lock(self.path):
            edrp.require(not self.path.exists(), 'A Lecture review journal already exists')
            edrp.store(self.path, {'schema':edrp.SCHEMA,'policy':policy,'events':[],
                                  'lecture':{'schema':1,'requests':{},'reviews':{},'current':{}}})
        return self.status()

    def run(self, operation, payload):
        operations = {'request':self.request, 'review':self.review, 'delegate':self.delegate,
                      'outcome':self.outcome, 'verification':self.verification,
                      'recheck':self.recheck, 'gate':self.gate}
        edrp.require(operation in operations, 'Unknown Lecture operation')
        with edrp.journal_lock(self.path):
            state = edrp.read(self.path)
            self.host = state['lecture']
            self.engine = edrp.from_file(self.root, self.path)
            self.events = state['events']
            result = operations[operation](payload)
            edrp.store(self.path, state)
        return result

    def apply(self, event):
        self.engine.apply(event)
        self.events.append(event)

    def status(self):
        state = edrp.read(self.path)
        engine = edrp.from_file(self.root, self.path)
        return {'requests':state['lecture']['requests'],
                'reviews':state['lecture']['reviews'],
                'current_review':state['lecture']['current'],
                'findings':{key:value['status'] for key,value in engine.findings.items()},
                'gates':list(engine.passed)}

    def request(self, payload):
        gate = payload['gate']
        artifacts = payload['artifacts']
        reviewer = payload['reviewer']
        checks = payload['checks']
        edrp.require(gate in GATES and reviewer in self.engine.reviewers and
                     isinstance(artifacts,list) and artifacts and isinstance(checks,list) and
                     checks and all(map(edrp.label,checks)), 'Review needs authority, candidates and domain checks')
        for item in artifacts:
            edrp.artifact(self.root,item)
        candidates = {item['id']:item for item in artifacts}
        edrp.require(len(candidates) == len(artifacts), 'Candidate artifact IDs must be unique')
        current_id = self.host['current'].get(gate)
        if gate == 'FINAL':
            plan_gate = self.engine.passed.get('PLAN')
            edrp.require(plan_gate is not None, 'FINAL requires the accepted PLAN')
            self.engine.gate('PLAN', plan_gate['artifacts'])
        edrp.require(not any(value['state']=='OPEN' and value['packet']['gate']==gate
                             for value in self.host['requests'].values()), 'A review request is already pending')
        unresolved = {key:row for key,row in self.engine.findings.items()
                      if GATES.index(row['finding']['gate']) <= GATES.index(gate) and
                      (row['status'] != 'VERIFIED_CLOSED' or row['finding']['round'] == current_id)}
        focus = []
        if unresolved:
            focus = self.engine.projection(sorted(unresolved))
            for row in focus:
                after = row['submission']['after']
                edrp.require(candidates.get(after['id']) == after, 'Re-review subject differs from corrected candidate')
        edrp.require(not current_id or bool(focus) or payload.get('new_basis'),
                     'Repeat needs current finding progress or documented new evidence')
        if current_id and not focus:
            edrp.verify_ref(self.root, payload['new_basis'])
            previous = self.host['reviews'][current_id]
            edrp.require(edrp.label(payload.get('justification')) and
                         payload['new_basis']['sha256'] != previous['result']['sha256'],
                         'Repeat needs specific new evidence and a justification')
        if focus:
            proposal = {'type':'rereview','findings':sorted(unresolved),
                        'regression_check':'; '.join(checks)}
            proposal.update({key:payload[key] for key in
                             ('justification','expected_information','independent_reviewer','new_basis')
                             if key in payload})
            self.apply(proposal)
        packet = {'gate':gate,'artifacts':artifacts,'reviewer':reviewer,'checks':checks,
                  'previous_review':current_id,'findings':focus,'new_basis':payload.get('new_basis')}
        key = edrp.fingerprint(packet)
        edrp.require(key not in self.host['requests'], 'Identical review request already exists')
        self.host['requests'][key] = {'state':'OPEN','packet':packet}
        return {'packet_sha256':key,'packet':packet}

    def review(self, payload):
        request_hash = payload['packet_sha256']
        queued = self.host['requests'][request_hash]
        packet = queued['packet']
        edrp.require(queued['state']=='OPEN','Review request already consumed')
        source = edrp.reference(self.root,payload['result'])
        result = edrp.read(self.root/source['path'])
        edrp.require(result.get('packet_sha256')==request_hash and result.get('reviewer')==packet['reviewer'] and
                     result.get('verdict') in {'PASS','REVISE','HOLD'} and
                     isinstance(result.get('findings'),list) and isinstance(result.get('checks'),dict) and
                     set(result['checks'])==set(packet['checks']) and
                     all(type(value) is bool for value in result['checks'].values()),
                     'Review receipt must identify exact input, reviewer and every requested check')
        candidates = {item['id']:edrp.artifact(self.root,item) for item in packet['artifacts']}
        verdict = result['verdict']
        edrp.require(verdict!='REVISE' or bool(result['findings']), 'REVISE requires concrete findings')
        edrp.require(verdict!='PASS' or (all(result['checks'].values()) and
                     not any(item.get('blocking') for item in result['findings'])),
                     'PASS conflicts with required review work')
        sequence = str(len(self.host['reviews'])+1)
        review_id = 'lecture-review-'+sequence
        finding_ids = []
        for index, finding in enumerate(result['findings']):
            key = f'{review_id}-f{index+1}'
            role = MODALITIES[finding['modality']]
            event = {'type':'finding','id':key,'round':review_id,'reviewer':packet['reviewer'],
                     'gate':packet['gate'],'reviewed':candidates[finding['artifact_id']],
                     'source':source,'text_pointer':['findings',index,'wording'],
                     'wording':finding['wording'],'component':finding['component'],'severity':finding['severity'],
                     'blocking':finding['blocking'],'required_action':finding['required_action'],
                     'acceptance':finding['acceptance'],'specialist_role':role}
            self.apply(event)
            finding_ids.append(key)
        if verdict=='PASS':
            self.engine.gate(packet['gate'],packet['artifacts'])
        review = {'id':review_id,'gate':packet['gate'],'packet_sha256':request_hash,
                  'result':source,'artifacts':packet['artifacts'],'verdict':verdict,'findings':finding_ids,
                  'reviewer':packet['reviewer']}
        self.host['reviews'][review_id] = review
        self.host['current'][packet['gate']] = review_id
        queued['state'] = 'CONSUMED'
        return review

    def delegate(self, payload):
        key = payload['id']
        finding = self.engine.findings[key]['finding']
        role = finding['specialist_role']
        assignee = payload.get('assignee')
        if assignee is None and len(self.engine.specialists.get(role,[]))==1:
            assignee = self.engine.specialists[role][0]
        event = {'type':'assign','id':key,'role':role,'assignee':assignee,'kind':payload['kind'],
                 'task':payload['task'],'wording':finding['wording'],
                 'required_action':finding['required_action'],'component':finding['component'],
                 'reviewed':finding['reviewed'],'source':finding['source'],
                 'acceptance':finding['acceptance'],'finding_sha256':edrp.fingerprint(finding)}
        self.apply(event)
        return event

    def outcome(self, payload):
        row = self.engine.findings[payload['id']]
        self.current_finding(row['finding'])
        event = dict(payload,type='submit')
        self.apply(event)
        return event

    def verification(self, payload):
        row = self.engine.findings[payload['id']]
        self.current_finding(row['finding'])
        event = dict(payload,type='verify')
        self.apply(event)
        return event

    def recheck(self, payload):
        event = dict(payload,type='recheck')
        self.apply(event)
        return event

    def current_finding(self, finding):
        gate = finding['gate']
        current = self.host['current'].get(gate)
        edrp.require(current is not None, 'Finding has no current review checkpoint')
        source = self.host['reviews'][finding['round']]
        current_review = self.host['reviews'][current]
        edrp.verify_ref(self.root,source['result'])
        expected = {record['id']:record for record in current_review['artifacts']}
        edrp.require(expected.get(finding['reviewed']['id']) == finding['reviewed'],
                     'Finding references an older reviewed revision; reconcile it against the current candidate first')

    def gate(self, payload):
        gate = payload['gate']
        current = self.host['reviews'][self.host['current'][gate]]
        edrp.require(current['verdict']=='PASS' and payload['review']==current['id'] and
                     payload['reviewer']==current['reviewer'], 'Gate requires the current independent PASS')
        if gate=='FINAL':
            edrp.require('PLAN' in self.engine.passed, 'FINAL requires the accepted PLAN')
        event = {'type':'pass','gate':gate,'reviewer':current['reviewer'],
                 'proof':current['result'],'artifacts':current['artifacts']}
        self.apply(event)
        return {'status':'OWNER_REVIEW_PENDING' if gate=='FINAL' else 'PLAN_VERIFIED',
                'approval_authority':'owner','artifacts':current['artifacts']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=('init','request','review','delegate','outcome',
                                             'verification','recheck','gate','status'))
    parser.add_argument('--workspace',type=Path,required=True)
    parser.add_argument('--journal',default='edrp-journal.json')
    parser.add_argument('--input')
    args = parser.parse_args()
    supervisor = Supervisor(args.workspace,args.journal)
    try:
        if args.operation=='status':
            result=supervisor.status()
        else:
            payload=edrp.read(edrp.checked_file(supervisor.root,args.input))
            result=(supervisor.initialize(payload) if args.operation=='init'
                    else supervisor.run(args.operation,payload))
    except (OSError,ValueError,KeyError,TypeError) as error:
        parser.exit(2,f'Lecture review HOLD: {error}\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
