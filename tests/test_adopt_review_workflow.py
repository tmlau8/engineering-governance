from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from workflow import adopt_review_workflow as adoption


class WorkflowAdoptionTests(unittest.TestCase):
    def test_same_source_in_two_repositories_and_detect_local_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def repo(name):
                location = root / name
                location.mkdir()
                subprocess.run(['git', 'init', '-q', str(location)], check=True)
                return location

            source = repo('trusted source')
            guide = source / adoption.GUIDE
            guide.parent.mkdir()
            guide.write_bytes(b'The shared review process.\n')
            subprocess.run(['git', '-C', str(source), 'add', '.'], check=True)
            subprocess.run(['git', '-C', str(source), '-c', 'user.name=Fixture',
                            '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Guide'], check=True)
            pin = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
            guide.write_bytes(b'Uncommitted text must not ship.\n')

            with patch.object(adoption, 'SOURCE', source):
                first = None
                for project in (repo('existing project'), repo('fresh project')):
                    original = f'# {project.name}\n\nRetain local rules.  \n'.encode()
                    if first is None:
                        (project / 'AGENTS.md').write_bytes(original)
                    result = adoption.adopt(project, pin, apply=True)
                    self.assertEqual(result, adoption.adopt(project, pin))
                    self.assertEqual(result, adoption.adopt(project, pin, apply=True))
                    self.assertTrue((project / 'AGENTS.md').read_bytes().startswith(
                        original if first is None else b'# Contributor instructions\n'))
                    local_copy = project / adoption.LOCAL_GUIDE
                    self.assertEqual(local_copy.read_bytes(), b'The shared review process.\n')
                    if first is not None:
                        self.assertEqual(result, first)
                    first = result
                    subprocess.run(['git', '-C', str(project), 'add', '.'], check=True)
                    subprocess.run(['git', '-C', str(project), '-c', 'user.name=Fixture',
                                    '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Adopt'], check=True)
                    self.assertEqual(result, adoption.adopt(project, pin, require_committed=True))
                    local_copy.write_text('Unexpected local change')
                    with self.assertRaisesRegex(ValueError, 'differs from the selected source'):
                        adoption.adopt(project, pin)
                    with self.assertRaisesRegex(ValueError, 'Review the existing'):
                        adoption.adopt(project, pin, apply=True)


if __name__ == '__main__':
    unittest.main()
