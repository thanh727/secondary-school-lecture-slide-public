"""Offline tests of the production Lecture supervisor. No rendering or model calls."""

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/secondary-school-lecture-slide/scripts'
sys.path.insert(0, str(SCRIPTS))
import edrp
import lecture_supervisor


class LectureWorkflow(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.ops = lecture_supervisor.Supervisor(self.root, 'edrp-journal.json')
        self.ops.initialize({'gates':['PLAN','FINAL'], 'reviewers':['independent'],
                             'specialists':{'visual':['visual'], 'narration':['editor']}})
        self.presenter = self.file('presenter.txt','The school outfit has shorts.') | {'id':'presenter','version':'r1'}
        self.scope = {'gate':'PLAN','artifacts':[self.presenter], 'reviewer':'independent',
                      'checks':['visual claim','spoken language']}
        self.proof = self.file('visual-proof.txt','Independent direct observation of outfit a.')
        self.signoff = self.file('independent.txt','The illustrated sports kit contains shorts.')
        self.talk = self.file('revised-proof.txt','The new narration statement was checked against the approved script.')

    def file(self, path, text):
        (self.root/path).write_text(text)
        return edrp.reference(self.root,path)

    def review(self, packet, verdict, findings=(), *, name):
        body = {'packet_sha256':packet['packet_sha256'],'reviewer':'independent','verdict':verdict,
                'checks':dict.fromkeys(packet['packet']['checks'],verdict=='PASS'),'findings':list(findings)}
        self.file(name,json.dumps(body))
        return self.ops.run('review',{'packet_sha256':packet['packet_sha256'],'result':name})

    def issue(self, modality='source-visual', component='slide-13'):
        return {'modality':modality,'component':component,'artifact_id':'presenter','severity':'major',
                'blocking':True,'wording':'Verify the garment statement at this slide.',
                'required_action':'Compare the narration with the illustrated garment.',
                'acceptance':'The named item is visible in the source slide.'}

    def assign(self, finding, kind='evidence'):
        return self.ops.run('delegate',{'id':finding,'kind':kind,'task':'Check the exact crop and evidence record.'})

    def submit(self, actual, assignment, evidence, after=None, before=None):
        return self.ops.run('outcome',{'id':actual,'assignment_sha256':edrp.fingerprint(assignment),
            'actor':assignment['assignee'],'kind':assignment['kind'],'component':'slide-13',
            'before':before or self.presenter,'after':after or self.presenter,
            'evidence':[evidence],'explanation':'Compared the claim with the exact source cue.'})

    def verify(self, event):
        return self.ops.run('verification',{'id':event['id'],'verifier':'independent','component':'slide-13',
            'submission_sha256':edrp.fingerprint(event),'outcome':'close','proof':self.signoff,
            'acceptance':'The named item is visible in the source slide.',
            'observation':'Verified the crop against the recorded garment description.'})

    def test_lecture_current_findings_delegate_and_block_premature_pass(self):
        initial = self.ops.run('request',self.scope)
        review = self.review(initial,'REVISE',[self.issue()],name='review1.json')
        key = review['findings'][0]
        with self.assertRaisesRegex(ValueError,'No progress'):
            self.ops.run('request',self.scope)
        assignment = self.assign(key)
        stale = self.file('before-old.txt','Older narration') | {'id':'presenter','version':'r0'}
        with self.assertRaisesRegex(ValueError,'Stale revision'):
            self.submit(key,assignment,self.proof,before=stale)
        outcome = self.submit(key,assignment,self.proof)
        self.ops = lecture_supervisor.Supervisor(self.root,'edrp-journal.json')
        targeted = self.ops.run('request',self.scope)
        self.assertEqual(targeted['packet']['findings'][0]['submission']['after'],self.presenter)
        with self.assertRaisesRegex(ValueError,'unresolved'):
            self.review(targeted,'PASS',name='review2-unjustified.json')
        self.verify(outcome)
        good = self.review(targeted,'PASS',name='review2-verified.json')
        gate = self.ops.run('gate',{'gate':'PLAN','review':good['id'],'reviewer':'independent'})
        self.assertEqual(gate['status'],'PLAN_VERIFIED')
        edrp.require_gate(self.root,'edrp-journal.json','PLAN',self.presenter['sha256'])
        self.assertEqual(hashlib.sha256((self.root/'presenter.txt').read_bytes()).hexdigest(),self.presenter['sha256'])

    def test_delegation_preserves_the_exact_reviewer_request(self):
        initial = self.ops.run('request', self.scope)
        issue = self.issue(component='slide-40')
        issue['required_action'] = 'Confirm stripe direction in the illustration or remove the claim.'
        review = self.review(initial, 'REVISE', [issue], name='stripe-review.json')
        finding_id = review['findings'][0]

        assignment = self.ops.run('delegate', {
            'id': finding_id,
            'kind': 'evidence',
            'task': 'Compare the outfit crop with the spoken line.',
            'required_action': 'A caller-supplied substitute must not replace the reviewer request.',
        })

        self.assertEqual(assignment.get('required_action'), issue['required_action'])
        self.assertEqual(assignment.get('component'), issue['component'])
        self.assertEqual(assignment.get('reviewed'), self.presenter)
        self.assertEqual(assignment.get('source'), review['result'])
        self.assertEqual(assignment['acceptance'], issue['acceptance'])
        receipt = edrp.read(self.root / 'edrp-journal.json')['events'][-1]
        self.assertEqual(receipt, assignment)

    def test_multiple_findings_have_different_specialists(self):
        initial = self.ops.run('request',self.scope)
        review = self.review(initial,'REVISE',[self.issue(),self.issue('narration','slide-28')],name='multi.json')
        a,b = (self.assign(key) for key in review['findings'])
        self.assertEqual((a['assignee'],b['assignee']),('visual','editor'))

    def test_final_can_be_corrected_without_erasing_plan(self):
        plan = self.review(self.ops.run('request',self.scope),'PASS',name='plan.json')
        self.ops.run('gate',{'gate':'PLAN','review':plan['id'],'reviewer':'independent'})
        final_scope = self.scope | {'gate':'FINAL'}
        prior = self.review(self.ops.run('request',final_scope),'REVISE',[self.issue()],name='final1.json')
        self.assertEqual(self.ops.status()['gates'],['PLAN'])
        outcome = self.submit(prior['findings'][0],self.assign(prior['findings'][0]),self.proof)
        self.verify(outcome)
        result = self.review(self.ops.run('request',final_scope),'PASS',name='final2.json')
        gate = self.ops.run('gate',{'gate':'FINAL','review':result['id'],'reviewer':'independent'})
        self.assertEqual((gate['status'],gate['approval_authority']),('OWNER_REVIEW_PENDING','owner'))

    def test_video_release_requires_exact_final_without_render(self):
        from unittest.mock import patch
        media_scripts=SCRIPTS.parents[1]/'lesson-video-producer/scripts'
        sys.path.insert(0,str(media_scripts))
        import lesson_video
        out=self.root/'out'
        out.mkdir()
        video=self.file('out/Narrated-Presentation.mp4','unchanged existing delivery stub') | {'id':'movie','version':'r1'}
        with patch.object(lesson_video,'verify',return_value={'status':'TECHNICAL_PASS'}):
            with self.assertRaisesRegex(ValueError,'FINAL acceptance'):
                lesson_video.release_check(out,self.root,'edrp-journal.json')
            plan=self.review(self.ops.run('request',self.scope),'PASS',name='plan.json')
            self.ops.run('gate',{'gate':'PLAN','review':plan['id'],'reviewer':'independent'})
            packet=self.ops.run('request',self.scope | {'gate':'FINAL','artifacts':[self.presenter,video]})
            final=self.review(packet,'PASS',name='final-release.json')
            self.ops.run('gate',{'gate':'FINAL','review':final['id'],'reviewer':'independent'})
            self.assertFalse(lesson_video.release_check(out,self.root,'edrp-journal.json')['release_authorized'])


if __name__=='__main__':
    unittest.main()
