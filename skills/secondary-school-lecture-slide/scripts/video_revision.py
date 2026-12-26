"""Guard the Lecture PLAN correction and produce a local, scoped re-review request."""
from pathlib import Path

from edrp import SCHEMA, artifact, checked_file, fingerprint, from_file, require, verify_ref


def verify_correction(root, active_review, correction):
    root = Path(root).resolve(strict=True)
    require(correction.get('schema') == SCHEMA, 'Stale PLAN receipt: require a finding-specific EDRP correction')
    verify_ref(root, active_review['result'])
    current = artifact(root, active_review['presenter'])
    require(correction.get('before') == current and correction.get('review') == active_review['result'],
            'Stale PLAN receipt: correction does not bind the latest reviewed Presenter and finding source')
    updated = artifact(root, correction['after'])
    ids = active_review['blocking_findings']
    require(isinstance(ids, list) and bool(ids) and set(ids) == set(correction.get('findings', [])),
            'PLAN correction must carry every current blocking finding')
    journal = from_file(root, checked_file(root, correction['journal']))
    packet = journal.projection(ids)
    for row in packet:
        require(row['finding']['source'] == active_review['result'] and row['finding']['reviewed'] == current and
                row['submission']['before'] == current and row['submission']['after'] == updated,
                'Finding refers to a different reviewer source or Presenter revision')
    return {'schema': SCHEMA, 'review': active_review['result'], 'presenter': updated, 'findings': packet,
            'local_packet_sha256': fingerprint(packet)}
