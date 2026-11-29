import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIRST = '01a00000-0000-7000-8000-000000000001'
SECOND = '01a00000-0000-7000-8000-000000000002'


class ReviewContinuationTests(unittest.TestCase):
    def test_revision_reopens_only_for_the_enrolled_session_in_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            workspace = base / 'fixture'
            workspace.mkdir()
            design = workspace / 'design.md'
            design.write_text('initial design\n')

            def git(*args):
                return subprocess.check_output(['git', '-C', str(workspace), *args], text=True).strip()

            git('init', '-q', '-b', 'feature/review')
            git('add', 'design.md')
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Write design')
            head = git('rev-parse', 'HEAD')
            state_path = base / 'state.json'
            state = {'enabled': True, 'workspace': str(workspace), 'branch': 'feature/review',
                     'task': 'FIXTURE', 'enrolled_revision': head, 'decision_reference': 'fixture decision',
                     'design_paths': ['design.md'], 'submitted_revisions': {}}

            def save():
                state_path.write_text(json.dumps(state))
                state_path.chmod(0o600)

            def send(*args, **changes):
                event = {'hook_event_name': 'Stop', 'cwd': str(workspace),
                         'session_id': FIRST, 'stop_hook_active': False, **changes}
                output = subprocess.check_output(
                    [sys.executable, '-I', '-B', str(ROOT / 'workflow/review_stop_hook.py'), str(state_path), *args],
                    text=True, input=json.dumps(event), timeout=10)
                return json.loads(output)

            save()
            self.assertEqual(send(), {})
            self.assertIn('hookSpecificOutput', send(hook_event_name='UserPromptSubmit', prompt='Continue FIXTURE'))
            self.assertIn(head, send()['reason'])
            self.assertEqual(send(session_id=SECOND), {})
            self.assertEqual(send(cwd=str(base)), {})
            self.assertEqual(send(stop_hook_active=True), {})
            state['submitted_revisions'][head] = {'state': 'dispatched', 'evidence': 'fixture'}
            save()
            self.assertEqual(send()['decision'], 'block')
            state['submitted_revisions'][head]['all_assignments_reconciled'] = True
            save()
            self.assertEqual(send(), {})

            design.write_text('revised design\n')
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qam', 'Revise design')
            self.assertIn(git('rev-parse', 'HEAD'), send()['reason'])
            self.assertEqual(send(FIRST, cwd=str(base)), {})
            existing_binding = state_path.with_suffix('.session.json').read_bytes()
            state['existing_chat'] = {'session_id': FIRST, 'cwd': str(base)}
            save()
            self.assertEqual(send(), {})
            self.assertEqual(send(FIRST), {})
            self.assertIn(git('rev-parse', 'HEAD'), send(FIRST, cwd=str(base))['reason'])
            self.assertIn('hookSpecificOutput', send(FIRST, cwd=str(base), hook_event_name='UserPromptSubmit', prompt='Go ahead'))
            self.assertEqual(state_path.with_suffix('.session.json').read_bytes(), existing_binding)
            self.assertEqual(send(FIRST, cwd=str(base), session_id=SECOND), {})
            self.assertEqual(send(FIRST, cwd=str(base), session_id=SECOND, prompt='x' * 66000), {})
            self.assertEqual(send(SECOND, cwd=str(base), session_id=SECOND), {})
            design.rename(workspace / 'other.md')
            git('add', '-A')
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Out of scope')
            self.assertEqual(send(FIRST, cwd=str(base)), {})
            state_path.write_text('[]')
            self.assertEqual(send(FIRST, cwd=str(base), session_id=SECOND), {})
            self.assertIn('systemMessage', send(FIRST, cwd=str(base)))


if __name__ == '__main__':
    unittest.main()
