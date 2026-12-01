"""Tests for v0.5 relocation. Reuse fixture methods, not inherited test cases."""
import json
from pathlib import Path
import unittest
from test_skeleton import SkeletonTests, PY

class LayoutTests(unittest.TestCase):
    setUp = SkeletonTests.setUp
    tearDown = SkeletonTests.tearDown
    put = SkeletonTests.put
    run_cmd = SkeletonTests.run_cmd
    install = SkeletonTests.install

    def seed_repo(self):
        root=self.target; self.run_cmd('git','init',root)
        for path,content in [('src/main.py','original'),('.github/workflows/test.yml','workflow'),('.gitignore','/cache/\n'),('.gitattributes','* text=auto\n'),('README.md','app docs')]:
            self.put(root/path,content)
        self.run_cmd('git','-C',root,'add','--','src/main.py','.github/workflows/test.yml','.gitignore','.gitattributes','README.md')
        self.run_cmd('git','-C',root,'-c','user.name=CES','-c','user.email=ces@example.invalid','commit','-m','base')
        return self.run_cmd('git','-C',root,'rev-parse','HEAD').stdout

    def test_split_preserves_git_and_app_files(self):
        root=self.target; head=self.seed_repo()
        self.put(root/'.env','private local data');self.put(root/'.agents/custom.txt','custom')
        self.run_cmd('git','-C',root,'branch','existing-branch')
        self.run_cmd('git','-C',root,'tag','v1')
        self.run_cmd('git','-C',root,'remote','add','origin','https://example.invalid/app.git')
        self.put(root/'src/main.py','staged');self.run_cmd('git','-C',root,'add','--','src/main.py');self.put(root/'src/main.py','unstaged')
        status=self.run_cmd('git','-C',root,'status','--porcelain').stdout
        self.install();self.assertFalse((root/'app').exists());self.assertEqual((root/'src/main.py').read_text(encoding='utf-8'),'unstaged')
        self.install('--apply');app=root/'app'
        self.assertEqual(self.run_cmd('git','-C',app,'rev-parse','HEAD').stdout,head)
        self.assertEqual(sorted(self.run_cmd('git','-C',app,'status','--porcelain').stdout.splitlines()),sorted(status.splitlines()+[' M .gitignore']))
        self.assertIn('/cache/',(app/'.gitignore').read_text(encoding='utf-8'))
        self.run_cmd('git','-C',app,'check-ignore','bin/example.exe')
        self.assertIn('existing-branch',self.run_cmd('git','-C',app,'branch').stdout)
        self.assertIn('v1',self.run_cmd('git','-C',app,'tag').stdout)
        self.assertEqual(self.run_cmd('git','-C',app,'remote','get-url','origin').stdout.strip(),'https://example.invalid/app.git')
        self.assertEqual((app/'.env').read_text(encoding='utf-8'),'private local data')
        self.assertEqual((app/'.github/workflows/test.yml').read_text(encoding='utf-8'),'workflow')
        self.assertEqual((app/'.agents/custom.txt').read_text(encoding='utf-8'),'custom')
        self.assertFalse((root/'src').exists());self.assertFalse((root/'.github').exists())
        self.assertEqual(self.run_cmd('git','-C',root,'remote').stdout.strip(),'')
        self.run_cmd('git','-C',root,'check-ignore','app/')
        self.assertEqual(self.run_cmd('git','-C',root,'ls-files','--','app').stdout,'')
        meta=json.loads((root/'.ces/project.json').read_text(encoding='utf-8'))
        self.assertEqual(Path(meta['application_root']),app)
        self.put(app/'AGENTS.md','app user file after migration')
        self.install('--apply')
        self.assertEqual((app/'AGENTS.md').read_text(encoding='utf-8'),'app user file after migration')
        self.assertEqual(self.run_cmd('git','-C',app,'rev-parse','HEAD').stdout,head)
        self.assertFalse((app/'app').exists())

    def test_split_refuses_ambiguous_app(self):
        self.put(self.target/'app/source.txt','keep');self.put(self.target/'AGENTS.md','old')
        self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
        self.assertEqual((self.target/'app/source.txt').read_text(encoding='utf-8'),'keep')
        self.assertEqual((self.target/'AGENTS.md').read_text(encoding='utf-8'),'old')

    def test_split_refuses_linked_worktree(self):
        root=self.target;self.seed_repo()
        self.run_cmd('git','-C',root,'worktree','add','-b','other',self.base/'wt','HEAD')
        self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
        self.assertTrue((root/'.git').is_dir());self.assertFalse((root/'app').exists())

    def test_split_refuses_nested_repo(self):
        self.put(self.target/'source.txt','keep');nested=self.target/'nested';nested.mkdir();self.run_cmd('git','init',nested)
        self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
        self.assertTrue((nested/'.git').is_dir());self.assertFalse((self.target/'app').exists())

    def test_upgrade_v04_keeps_memory_and_app_history(self):
        root=self.target;head=self.seed_repo()
        self.put(root/'.ces/project.json',json.dumps({'format':'ces-project-v1','id':'old-id','root':str(root)}))
        self.put(root/'.ces/memory/CURRENT.md','old knowledge')
        self.put(root/'.ces/state/validation.json',json.dumps({'cwd':'.','maker_checks':[], 'validator':[PY,'-c','pass']}))
        self.put(root/'.ces/state/loop-state.md','durable state')
        self.install('--apply')
        meta=json.loads((root/'.ces/project.json').read_text(encoding='utf-8'))
        self.assertEqual(meta['id'],'old-id');self.assertIn('old knowledge',(root/'.ces/memory/CURRENT.md').read_text(encoding='utf-8'))
        self.assertEqual((root/'.ces/state/loop-state.md').read_text(encoding='utf-8'),'durable state')
        self.assertEqual(self.run_cmd('git','-C',root/'app','rev-parse','HEAD').stdout,head)
        self.assertTrue(json.loads((root/'.ces/state/validation.json').read_text(encoding='utf-8'))['layout_pending'])
        wt=root/'.ces/worktrees/T1';wt.mkdir(parents=True)
        r=self.run_cmd(PY,root/'.ces/tools/validate.py','--root',root,'--worktree',wt,'--issue','T1','--criterion','x',ok=False)
        self.assertNotEqual(r.returncode,0);self.assertIn('layout',r.stdout)

    def test_refuse_install_into_app(self):
        self.install('--apply');app=self.target/'app';self.put(app/'keep.txt','keep')
        self.assertNotEqual(self.install('--apply',target=app,ok=False).returncode,0)
        self.assertEqual((app/'keep.txt').read_text(encoding='utf-8'),'keep');self.assertFalse((app/'.ces').exists())

    def test_operational_skills_installed(self):
        self.install('--apply')
        for name in ('operation-routing','project-import','operational-execution'):
            self.assertTrue((self.target/f'.agents/skills/{name}/SKILL.md').is_file())
        self.assertEqual(len(list((self.target/'.agents/skills').glob('*/SKILL.md'))),16)
        self.assertTrue((self.target/'app/.git').is_dir());self.assertTrue((self.target/'.git').is_dir())

# Do not discover the imported base TestCase a second time.
del SkeletonTests
