import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from native_judge.clangd_completion import ClangdSession


@unittest.skipUnless(shutil.which('clangd'), 'clangd is not installed')
class ClangdCompletionTest(unittest.TestCase):
    def test_members_signatures_and_draft_isolation(self):
        session = ClangdSession()
        try:
            header = '#include <bits/stdc++.h>' if sys.platform == 'darwin' else '#include <vector>'
            prefix = header + '\nusing namespace std;\nint main(){\nvec\n}'
            types = session.query(prefix, 'cpp', 'types', 3, 3, 'completion')
            self.assertTrue(any('vector' in item['label'] for item in types['items']))
            first = header + '\nusing namespace std;\nint main(){\nvector<int> nums;\nnums.\n}\n'
            result = session.query(first, 'cpp', 'first', 4, 5, 'completion')
            items = result['items'] if isinstance(result, dict) else result
            member = next(item for item in items if 'push_back' in item['label'])
            self.assertEqual(member['textEdit']['newText'], 'push_back')
            self.assertTrue(any('size' in item['label'] for item in items))
            call = first.replace('nums.\n', 'nums.push_back(\n')
            signatures = session.query(call, 'cpp', 'first', 4, 15, 'signature')
            self.assertTrue(any('push_back' in item['label'] for item in signatures['signatures']))
            other = 'int oldUniqueIdentifier;\nint main(){oldUni\n}'
            session.query(other, 'cpp', 'old-question', 1, 17, 'completion')
            fresh = 'int main(){oldUni\n}'
            result = session.query(fresh, 'cpp', 'new-question', 0, 17, 'completion')
            items = result['items'] if isinstance(result, dict) else result
            self.assertFalse(any('oldUniqueIdentifier' in item['label'] for item in items))
        finally:
            session.close()


if __name__ == '__main__':
    unittest.main()
