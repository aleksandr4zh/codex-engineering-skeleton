"""Deterministic tests of app-only Git and the reserved binary directory."""
import unittest
from test_skeleton import SkeletonTests, PY


class BinaryPolicyTests(unittest.TestCase):
    setUp = SkeletonTests.setUp
    tearDown = SkeletonTests.tearDown
    put = SkeletonTests.put
    run_cmd = SkeletonTests.run_cmd
    install = SkeletonTests.install
    make_link = SkeletonTests.make_link
    remove_link = SkeletonTests.remove_link

    def test_new_app_bin_is_ignored_and_root_git_excludes_app(self):
        root = self.target
        self.install()
        self.assertFalse((root/'app').exists())
        self.install('--apply')
        app = root/'app'
        self.assertTrue((app/'bin').is_dir())
        self.assertTrue((app/'.git').is_dir())
        self.assertFalse((app/'bin/.git').exists())
        self.put(app/'bin/program.exe','binary')
        self.put(app/'src/main.txt','source')
        self.run_cmd('git','-C',app,'check-ignore','bin/program.exe')
        self.run_cmd('git','-C',root,'check-ignore','app/src/main.txt')
        self.run_cmd('git','-C',app,'add','--','.gitignore','src/main.txt')
        self.assertNotIn('bin/',self.run_cmd('git','-C',app,'ls-files').stdout)
        self.assertEqual(self.run_cmd('git','-C',root,'ls-files','--','app').stdout,'')
        before = (app/'.gitignore').read_bytes()
        self.install('--apply')
        self.assertEqual((app/'.gitignore').read_bytes(),before)
        self.assertEqual((app/'bin/program.exe').read_text(encoding='utf-8'),'binary')

    def test_preserve_ignore_bytes_and_append_after_negation(self):
        root = self.target
        original = b'# user rules\r\n/cache/\r\n/bin/\r\n!/bin/'
        (root/'.gitignore').write_bytes(original)
        self.install('--apply')
        app = root/'app'
        raw = (app/'.gitignore').read_bytes()
        self.assertTrue(raw.startswith(original+b'\r\n'))
        self.assertTrue(raw.endswith(b'/bin/\r\n'))
        self.run_cmd('git','-C',app,'check-ignore','bin/x.dll')
        self.install('--apply')
        self.assertEqual((app/'.gitignore').read_bytes(),raw)

    def test_refuse_tracked_bin_before_migration_even_if_ignored(self):
        root = self.target
        self.run_cmd('git','init',root)
        self.put(root/'bin/source.txt','source')
        self.put(root/'AGENTS.md','old')
        self.run_cmd('git','-C',root,'add','--','bin/source.txt')
        self.put(root/'.gitignore','/bin/\n')
        result = self.install('--apply',ok=False)
        self.assertNotEqual(result.returncode,0)
        self.assertFalse((root/'app').exists())
        self.assertEqual((root/'bin/source.txt').read_text(encoding='utf-8'),'source')
        self.assertEqual((root/'AGENTS.md').read_text(encoding='utf-8'),'old')

    def test_refuse_unclassified_bin_without_git(self):
        self.put(self.target/'bin/unknown.dat','keep')
        self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
        self.assertFalse((self.target/'app').exists())
        self.assertTrue((self.target/'bin/unknown.dat').is_file())

    def test_refuse_bin_link_on_update(self):
        self.install('--apply')
        app = self.target/'app'
        outside = self.base/'external'; outside.mkdir(); self.put(outside/'keep','keep')
        (app/'bin').rmdir(); self.make_link(app/'bin',outside)
        try:
            self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
            self.assertEqual((outside/'keep').read_text(encoding='utf-8'),'keep')
        finally:
            self.remove_link(app/'bin')

    def test_helper_repairs_rule_without_touching_index(self):
        self.install('--apply')
        app = self.target/'app'; helper = self.target/'.ces/tools/binary_policy.py'
        self.put(app/'.gitignore','/custom/\n')
        self.run_cmd('git','-C',app,'add','--','.gitignore')
        staged = self.run_cmd('git','-C',app,'show',':.gitignore').stdout
        self.run_cmd(PY,helper)
        self.assertEqual((app/'.gitignore').read_text(encoding='utf-8'),'/custom/\n')
        self.run_cmd(PY,helper,'--apply')
        self.assertEqual(self.run_cmd('git','-C',app,'show',':.gitignore').stdout,staged)
        self.run_cmd('git','-C',app,'check-ignore','bin/output.exe')


del SkeletonTests
