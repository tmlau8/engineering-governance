import datetime as dt
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from workflow import reviewer_readiness as readiness


class ReviewerReadinessTests(unittest.TestCase):
    def test_missing_partial_ready_stale_and_revoked_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
            binding = {'repository': 'fixture/repo', 'repository_id': 1}
            roles = {'specialist:security', 'adversarial'}
            evidence = b'Synthetic evidence bytes for validation fixtures only.'
            (root / 'proof.txt').write_bytes(evidence)
            routes = []
            roster = root / 'reviewer-routes.json'

            def save():
                roster.write_text(json.dumps({'schema_version': 1, 'binding': binding, 'routes': routes}))

            def assess():
                return readiness.assess(binding, roles, root, now)

            self.assertTrue(all(slot['status'] == 'route_missing' for slot in assess().values()))
            route = {'kind': 'independent_human', 'reviewer': 'fixture-reviewer', 'role': 'specialist:security',
                     'dispatch_ref': 'fixture dispatch', 'owner_decision_ref': 'fixture approval',
                     'valid_until': '2026-02-01T00:00:00Z', 'evidence_path': 'proof.txt',
                     'evidence_sha256': hashlib.sha256(evidence).hexdigest()}
            routes.append(route)
            save()
            self.assertEqual(assess()['adversarial']['status'], 'route_missing')
            self.assertEqual(assess()['specialist:security']['status'], 'evidence_recorded')
            routes.append(dict(route, role='adversarial'))
            save()
            self.assertTrue(all(slot['status'] == 'evidence_recorded' for slot in assess().values()))
            with self.assertRaisesRegex(ValueError, 'BINDING_CHANGED'):
                readiness.assess({'repository_id': 2}, roles, root, now)
            route['valid_until'] = '2025-02-01T00:00:00Z'
            save()
            self.assertEqual(assess()['specialist:security']['reason'], 'REVIEWER_ROUTE_STALE')
            (root / 'proof.txt').write_bytes(b'changed')
            self.assertEqual(assess()['adversarial']['reason'], 'REVIEWER_ROUTE_EVIDENCE_CHANGED')
            routes.clear()
            save()
            self.assertTrue(all(slot['status'] == 'route_missing' for slot in assess().values()))

    def test_semantic_only_specialists_keep_adversarial_and_quality(self):
        roles = readiness.requested_roles({'path_based_assignments': []}, ['architecture'])
        self.assertEqual(roles, {'specialist:architecture', 'adversarial', 'quality'})
