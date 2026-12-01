import base64, json, os, subprocess, sys, tempfile, tomllib, unittest
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
PY=sys.executable

class SkeletonTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name).resolve(); self.target=self.base/"target с пробелом 'CES"; self.target.mkdir(); self.home=self.base/'home';self.home.mkdir()
        self.env={**os.environ,'HOME':str(self.home),'USERPROFILE':str(self.home),'LOCALAPPDATA':str(self.home/'AppData/Local'),'APPDATA':str(self.home/'AppData/Roaming'),'CODEX_HOME':str(self.home/'.codex'),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
        self.env.pop('MNEMOSYNE_DATA_DIR',None)
    def tearDown(self): self.tmp.cleanup()
    def put(self,p,text): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8')
    def run_cmd(self,*args,input=None,ok=True):
        r=subprocess.run([str(x) for x in args],input=input,encoding='utf-8',errors='replace',capture_output=True,env=self.env,cwd=self.base,timeout=60)
        if ok: self.assertEqual(r.returncode,0,r.stdout+r.stderr)
        return r
    def install(self,*flags,ok=True,target=None):
        if os.name=='nt' or '--apply' not in flags:
            return self.run_cmd(PY,REPO/'install.py','--target',target or self.target,*flags,ok=ok)
        # Portable deterministic helper simulation only; production CLI rejects non-Windows apply.
        code="import sys; sys.path.insert(0,sys.argv.pop(1)); import install; from pathlib import Path; p=Path(sys.argv[1]); install.install(p.resolve(),True,'--github' in sys.argv,'--install-memory' in sys.argv)"
        return self.run_cmd(PY,'-c',code,REPO,target or self.target,*flags,ok=ok)
    def make_link(self,link,dest):
        if os.name=='nt': self.run_cmd('cmd.exe','/d','/c','mklink','/J',link,dest)
        else: link.symlink_to(dest,target_is_directory=True)
    def remove_link(self,link):
        if os.name=='nt': link.rmdir()
        else: link.unlink()
    def hook(self,event,**kwargs):
        r=self.run_cmd(PY,self.target/'.codex/hooks/lifecycle.py',self.target,input=json.dumps({'hook_event_name':event,'session_id':'one','cwd':str(self.target),**kwargs})); return json.loads(r.stdout)
    def test_dry_run(self):
        self.put(self.target/'AGENTS.md','old');self.install();self.assertEqual((self.target/'AGENTS.md').read_text(encoding='utf-8'),'old');self.assertFalse((self.target/'.ces').exists())
    def test_full_replace_project_only(self):
        for rel in ['AGENTS.md','AGENTS.override.md','src/AGENTS.md','.codex/config.toml','.codex/hooks.json','.codex/agents/old.toml','.agents/skills/old/SKILL.md']:
            self.put(self.target/rel,'old')
        self.put(self.target/'src/main.py','app');self.put(self.home/'.codex/config.toml','global');self.put(self.home/'.agents/skills/other/SKILL.md','global');self.put(self.base/'other/AGENTS.md','neighbor');self.put(self.target/'nested/README.md','nested')
        self.install('--apply','--github');self.assertFalse((self.target/'app/src/AGENTS.md').exists());self.assertFalse((self.target/'AGENTS.override.md').exists());self.assertFalse((self.target/'.codex/agents/old.toml').exists());self.assertFalse((self.target/'.agents/skills/old').exists());self.assertEqual((self.target/'app/src/main.py').read_text(encoding='utf-8'),'app');self.assertEqual((self.home/'.codex/config.toml').read_text(encoding='utf-8'),'global');self.assertEqual((self.home/'.agents/skills/other/SKILL.md').read_text(encoding='utf-8'),'global');self.assertEqual((self.base/'other/AGENTS.md').read_text(encoding='utf-8'),'neighbor');self.assertEqual((self.target/'app/nested/README.md').read_text(encoding='utf-8'),'nested');self.assertFalse(list(self.target.rglob('*.bak')))
        with (self.target/'.codex/config.toml').open('rb') as f: cfg=tomllib.load(f)
        self.assertIn('github',cfg['mcp_servers']);self.assertEqual(cfg['mcp_servers']['mnemosyne']['env']['MNEMOSYNE_DATA_DIR'],str(self.target/'.ces/runtime/mnemosyne'))
    def test_preserve_ces_memory(self):
        self.install('--apply');p=self.target/'.ces/memory/CURRENT.md';p.write_text('durable');state=self.target/'.ces/state/loop-state.md';state.write_text('durable state');meta=(self.target/'.ces/project.json').read_text(encoding='utf-8');self.install('--apply');self.assertEqual(p.read_text(encoding='utf-8'),'durable');self.assertEqual(state.read_text(encoding='utf-8'),'durable state');self.assertEqual(meta,(self.target/'.ces/project.json').read_text(encoding='utf-8'))
    def test_refuse_symlink(self):
        external=self.base/'external';external.mkdir();self.put(external/'keep','keep');self.make_link(self.target/'.codex',external);self.put(self.target/'AGENTS.md','old');r=self.install('--apply',ok=False);self.assertNotEqual(r.returncode,0);self.assertEqual((self.target/'AGENTS.md').read_text(encoding='utf-8'),'old');self.assertEqual((external/'keep').read_text(encoding='utf-8'),'keep')
    def test_refuse_home(self): self.assertNotEqual(self.install('--apply',target=self.home,ok=False).returncode,0)
    def test_refuse_nested_repo_path(self):
        self.run_cmd('git','init',self.target);nested=self.target/'child';nested.mkdir();self.assertNotEqual(self.install('--apply',target=nested,ok=False).returncode,0)
    def test_project_separation(self):
        self.install('--apply');other=self.base/'other';other.mkdir();self.install('--apply',target=other)
        self.assertNotEqual(json.loads((self.target/'.ces/project.json').read_text(encoding='utf-8'))['id'],json.loads((other/'.ces/project.json').read_text(encoding='utf-8'))['id'])
        cfg=lambda p:tomllib.loads((p/'.codex/config.toml').read_text(encoding='utf-8'))['mcp_servers']['mnemosyne']['env']['MNEMOSYNE_DATA_DIR'];self.assertNotEqual(cfg(self.target),cfg(other))
    def test_hook_snapshot_and_delta(self):
        self.install('--apply');self.put(self.target/'.ces/memory/CURRENT.md','Goal one');r=self.hook('SessionStart');self.assertIn('Goal one',r['hookSpecificOutput']['additionalContext']);self.assertIn(str(self.target/'app'),r['hookSpecificOutput']['additionalContext']);r=self.hook('UserPromptSubmit',prompt='');self.assertNotIn('hookSpecificOutput',r);self.put(self.target/'.ces/memory/CURRENT.md','Goal two');r=self.hook('UserPromptSubmit',prompt='');self.assertIn('Goal two',r['hookSpecificOutput']['additionalContext'])
    def test_bounded_receipts(self):
        self.install('--apply');msg='CES_MEMORY: '+json.dumps({'kind':'decision','summary':'Use Python','source':'user'})
        self.hook('SubagentStop',agent_type='maker',last_assistant_message=msg);self.hook('SubagentStop',agent_type='maker',last_assistant_message=msg);inbox=self.target/'.ces/runtime/inbox';self.assertEqual(len(list(inbox.glob('*.json'))),1);r=self.hook('Stop',last_assistant_message='ordinary private text');self.assertEqual(r['decision'],'block');r=self.hook('Stop',stop_hook_active=True);self.assertEqual(r,{})
        self.hook('SubagentStop',last_assistant_message='CES_MEMORY: '+json.dumps({'kind':'decision','summary':'password=secret','source':'user'}));self.assertEqual(len(list(inbox.glob('*.json'))),1)
    def test_validator_fail_closed_and_pass(self):
        self.install('--apply');wt=self.target/'.ces/worktrees/T1';wt.mkdir(parents=True);cmd=[PY,self.target/'.ces/tools/validate.py','--root',self.target,'--worktree',wt,'--issue','T1','--criterion','example'];r=self.run_cmd(*cmd,ok=False);self.assertNotEqual(r.returncode,0);self.assertIn('VALIDATION_RESULT: FAIL',r.stdout)
        self.put(self.target/'.ces/state/validation.json',json.dumps({'cwd':'.','maker_checks':[],'validator':[PY,'-c','import os; assert os.environ["CES_CRITERION"]=="example"']}));r=self.run_cmd(*cmd);self.assertIn('VALIDATION_RESULT: PASS',r.stdout)
    def test_global_owned_skill_only(self):
        self.install('--apply');src=self.base/'reviewed';self.put(src/'SKILL.md','reviewed');self.put(self.home/'.agents/skills/external/SKILL.md','external');res=self.target/'.ces/tools/resources.py';r=self.run_cmd(PY,res,'remove','skill','external',ok=False);self.assertNotEqual(r.returncode,0);self.run_cmd(PY,res,'add-skill','managed',src);self.assertTrue((self.home/'.agents/skills/managed/SKILL.md').exists());self.run_cmd(PY,res,'remove','skill','managed');self.assertFalse((self.home/'.agents/skills/managed').exists());self.assertEqual((self.home/'.agents/skills/external/SKILL.md').read_text(encoding='utf-8'),'external')
    def test_agents_and_skills_syntax(self):
        agents=list((REPO/'skeleton/.codex/agents').glob('*.toml'));self.assertEqual(len(agents),19)
        for f in agents:
            a=tomllib.loads(f.read_text(encoding='utf-8'));self.assertEqual(a['name'],f.stem);self.assertTrue(a['description']);self.assertTrue(a['developer_instructions'])
        for f in (REPO/'skeleton/.agents/skills').glob('*/SKILL.md'): self.assertTrue(f.read_text(encoding='utf-8').startswith('---\nname: '+f.parent.name+'\n'))
    def test_atomic_task_assets_installed_and_replaced(self):
        self.install('--apply')
        for name in ('task_engineer','task_reviewer'):
            self.assertTrue((self.target/f'.codex/agents/{name}.toml').is_file())
        for name in ('task-decomposition','task-specification','task-review','strict-task-execution'):
            self.assertTrue((self.target/f'.agents/skills/{name}/SKILL.md').is_file())
        template=self.target/'.ces/templates/task.md'
        self.assertIn('## Acceptance Criteria',template.read_text(encoding='utf-8'))
        self.assertTrue((self.target/'.ces/templates/task-report.md').is_file())
        self.assertEqual((self.target/'.ces/version').read_text(encoding='utf-8'),(REPO/'VERSION').read_text(encoding='utf-8'))
        template.write_text('old template')
        draft=self.target/'.ces/state/task-drafts/T1.md';self.put(draft,'durable draft')
        self.install('--apply')
        self.assertIn('## Acceptance Criteria',template.read_text(encoding='utf-8'))
        self.assertEqual(draft.read_text(encoding='utf-8'),'durable draft')
    def test_atomic_task_contract_headings(self):
        template=(REPO/'skeleton/.ces/templates/task.md').read_text(encoding='utf-8')
        for field in ('Task ID','Objective','Background','Current State','Expected State','Prerequisites','Dependencies','Allowed Scope','Forbidden Scope','Implementation Steps','Technical Requirements','Edge Cases','Acceptance Criteria','Validation Steps','Expected Results','Memory References','Deliverables','Workspace, Git and Artifacts','Completion Report'):
            self.assertIn(f'## {field}\n',template)
        roles=REPO/'skeleton/.codex/agents'
        for name in ('maker','checker','orchestrator','database_administrator','memory_keeper','mcp_manager'):
            self.assertIn('strict-task-execution',tomllib.loads((roles/f'{name}.toml').read_text(encoding='utf-8'))['developer_instructions'])
    def artifact(self,*args,ok=True):
        return self.run_cmd(PY,self.target/'.ces/tools/artifacts.py',*args,ok=ok)
    def test_artifact_install_upgrade_preserves_data(self):
        self.install('--apply')
        for name in ('workspace_manager','git_manager','artifact_manager'):
            self.assertTrue((self.target/f'.codex/agents/{name}.toml').is_file())
        for name in ('workspace-management','git-management','artifact-management'):
            self.assertTrue((self.target/f'.agents/skills/{name}/SKILL.md').is_file())
        # Mimic v0.2 ignore file and existing local data.
        ignore=self.target/'.ces/.gitignore'; ignore.write_text('/runtime/\n/custom/')
        evidence=self.target/'.ces/artifacts/evidence/T1/log'; self.put(evidence,'keep')
        self.install('--apply'); self.install('--apply')
        self.assertEqual(evidence.read_text(encoding='utf-8'),'keep')
        self.assertIn('/custom/',ignore.read_text(encoding='utf-8').splitlines())
        self.assertEqual(ignore.read_text(encoding='utf-8').splitlines().count('/artifacts/'),1)
        self.run_cmd('git','-C',self.target,'check-ignore','.ces/artifacts/evidence/T1/log')
    def test_artifact_cleanup_owned_only(self):
        self.install('--apply'); data=json.loads(self.artifact('prepare','T1').stdout)
        paths={k:Path(v) for k,v in data['paths'].items()}
        self.artifact('prepare','T1'); self.artifact('prepare','T2')
        self.put(paths['temporary']/'scratch','delete'); self.put(paths['evidence']/'log','keep'); self.put(paths['deliverables']/'output','keep')
        other=self.target/'.ces/artifacts/temporary/T2/keep'; self.put(other,'other')
        app=self.target/'app/src/main.py'; self.put(app,'app')
        self.assertNotEqual(self.artifact('cleanup','T1',ok=False).returncode,0)
        wt=self.target/'.ces/worktrees/T1'; wt.mkdir(parents=True)
        self.assertNotEqual(self.artifact('cleanup','T1','--finished',ok=False).returncode,0)
        wt.rmdir(); self.assertEqual(json.loads(self.artifact('cleanup','T1','--finished').stdout)['status'],'REMOVED')
        self.assertFalse(paths['temporary'].exists())
        for path in (paths['evidence']/'log',paths['deliverables']/'output',other,app): self.assertTrue(path.is_file())
        self.assertEqual(json.loads(self.artifact('cleanup','T1','--finished').stdout)['status'],'ABSENT')
    def test_artifact_refuses_unowned_and_unsafe_id(self):
        self.install('--apply'); old=self.target/'.ces/artifacts/temporary/old/keep'; self.put(old,'user')
        for args in [('prepare','old'),('cleanup','old','--finished'),('prepare','../escape'),('cleanup','../escape','--finished')]:
            self.assertNotEqual(self.artifact(*args,ok=False).returncode,0)
        self.assertEqual(old.read_text(encoding='utf-8'),'user')
    def test_artifact_refuses_symlink_and_nested_repo(self):
        self.install('--apply'); self.artifact('prepare','T1'); temp=self.target/'.ces/artifacts/temporary/T1'
        external=self.base/'external'; self.put(external/'keep','safe'); self.make_link(temp/'link',external)
        self.assertNotEqual(self.artifact('cleanup','T1','--finished',ok=False).returncode,0); self.assertEqual((external/'keep').read_text(encoding='utf-8'),'safe')
        self.remove_link(temp/'link'); self.put(temp/'nested/.git/HEAD','keep')
        self.assertNotEqual(self.artifact('cleanup','T1','--finished',ok=False).returncode,0)
        self.assertTrue((temp/'nested/.git/HEAD').exists())
    def test_artifact_refuses_tracked_data(self):
        self.install('--apply'); self.artifact('prepare','T1'); temp=self.target/'.ces/artifacts/temporary/T1'; self.put(temp/'keep','tracked')
        self.run_cmd('git','-C',self.target,'add','-f','.ces/artifacts/temporary/T1/keep')
        self.assertNotEqual(self.artifact('cleanup','T1','--finished',ok=False).returncode,0)
        self.assertTrue((temp/'keep').exists())
    def test_artifact_install_refuses_symlink(self):
        self.install('--apply'); external=self.base/'external'; self.put(external/'keep','safe')
        path=self.target/'.ces/artifacts/temporary'; path.rmdir(); self.make_link(path,external)
        original=self.target/'AGENTS.md'; original.write_text('before')
        self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
        self.assertEqual(original.read_text(encoding='utf-8'),'before'); self.assertEqual((external/'keep').read_text(encoding='utf-8'),'safe')
    def test_windows_hook_config_and_unicode(self):
        self.install('--apply'); cfg=json.loads((self.target/'.codex/hooks.json').read_text(encoding='utf-8'))
        h=cfg['hooks']['SessionStart'][0]['hooks'][0]
        self.assertEqual(h['commandWindows'],h['command'])
        prefix='powershell.exe -NoProfile -NonInteractive -EncodedCommand '
        self.assertTrue(h['command'].startswith(prefix))
        code=base64.b64decode(h['command'][len(prefix):]).decode('utf-16-le')
        self.assertIn(str(self.target).replace("'","''"),code)
        self.assertIn('RedirectStandardInput = $true',code)
        self.put(self.target/'.ces/memory/CURRENT.md','Проект: память и кириллица')
        self.assertIn('память и кириллица',self.hook('SessionStart')['hookSpecificOutput']['additionalContext'])
    @unittest.skipUnless(os.name=='nt','requires real Windows PowerShell and cmd.exe')
    def test_windows_hook_native_shells(self):
        self.install('--apply'); self.put(self.target/'.ces/memory/CURRENT.md','Проверка UTF-8')
        cfg=json.loads((self.target/'.codex/hooks.json').read_text(encoding='utf-8'))
        cmd=cfg['hooks']['SessionStart'][0]['hooks'][0]['commandWindows']
        envelope=json.dumps({'hook_event_name':'SessionStart','session_id':'win-native','cwd':str(self.target)},ensure_ascii=False)
        for invocation in (cmd.split(), ['cmd.exe','/d','/c',cmd], ['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd]):
            r=self.run_cmd(*invocation,input=envelope)
            self.assertIn('Проверка UTF-8',json.loads(r.stdout)['hookSpecificOutput']['additionalContext'])
        stop=cfg['hooks']['SubagentStop'][0]['hooks'][0]['commandWindows']
        receipt={'kind':'decision','summary':'Решение на русском','source':'test'}
        event=json.dumps({'hook_event_name':'SubagentStop','last_assistant_message':'CES_MEMORY: '+json.dumps(receipt,ensure_ascii=False)},ensure_ascii=False)
        self.run_cmd('powershell.exe','-NoProfile','-NonInteractive','-Command',stop,input=event)
        inbox=self.target/'.ces/runtime/inbox'
        self.assertIn('Решение на русском',json.loads(next(inbox.glob('*.json')).read_text(encoding='utf-8'))['summary'])
    def test_registry_lock_and_reserved_names(self):
        self.install('--apply'); src=self.base/'reviewed';self.put(src/'SKILL.md','skill');res=self.target/'.ces/tools/resources.py'
        self.run_cmd(PY,res,'list')
        registry=self.home/'AppData/Local/CES/managed-resources.json'; self.assertTrue(registry.is_file())
        lock=registry.with_suffix('.lock'); lock.write_text('12345',encoding='utf-8')
        self.assertNotEqual(self.run_cmd(PY,res,'add-skill','sample',src,ok=False).returncode,0)
        self.assertFalse((self.home/'.agents/skills/sample').exists());self.assertEqual(lock.read_text(encoding='utf-8'),'12345')
        lock.unlink()
        for reserved in ('CON','nul','COM1','LPT9'):
            self.assertNotEqual(self.artifact('prepare',reserved,ok=False).returncode,0)
            self.assertNotEqual(self.run_cmd(PY,res,'add-skill',reserved,src,ok=False).returncode,0)
        self.run_cmd(PY,res,'add-skill','sample',src)
        self.assertNotEqual(self.run_cmd(PY,res,'add-skill','SAMPLE',src,ok=False).returncode,0)
        self.run_cmd(PY,res,'remove','skill','sample')
    def test_native_mnemosyne_path_and_mcp_config(self):
        self.install('--apply'); exe=self.target/'.ces/runtime/venv/Scripts/mnemosyne.exe';self.put(exe,'fake executable for path selection only')
        self.install('--apply'); cfg=tomllib.loads((self.target/'.codex/config.toml').read_text(encoding='utf-8'))
        self.assertEqual(Path(cfg['mcp_servers']['mnemosyne']['command']),exe)
        self.assertEqual(cfg['mcp_servers']['mnemosyne']['env']['PYTHONUTF8'],'1')
    def test_memory_preflight_preserves_old_config(self):
        self.install('--apply'); old=self.target/'AGENTS.md'; old.write_text('old rules',encoding='utf-8')
        self.put(self.target/'.ces/runtime/venv/Scripts/mnemosyne.exe','not a real executable')
        r=self.install('--apply','--install-memory',ok=False)
        self.assertNotEqual(r.returncode,0); self.assertEqual(old.read_text(encoding='utf-8'),'old rules')
    def test_refuse_nested_reparse_in_replace_tree(self):
        self.put(self.target/'AGENTS.md','old'); self.put(self.target/'.codex/config.toml','old')
        external=self.base/'external'; self.put(external/'keep','safe')
        self.make_link(self.target/'.codex/linked',external)
        self.assertNotEqual(self.install('--apply',ok=False).returncode,0)
        self.assertEqual((self.target/'AGENTS.md').read_text(encoding='utf-8'),'old')
        self.assertEqual((external/'keep').read_text(encoding='utf-8'),'safe')
    def test_local_git_worktree_native_paths(self):
        self.install('--apply');app=self.target/'app';self.put(app/'sample.txt','old')
        self.run_cmd('git','-C',app,'add','--','sample.txt')
        self.run_cmd('git','-C',app,'-c','user.name=CES','-c','user.email=ces@example.invalid','commit','-m','base')
        wt=self.target/'.ces/worktrees/T1';wt.parent.mkdir(parents=True,exist_ok=True)
        self.run_cmd('git','-C',app,'worktree','add','-b','fix/T1',wt,'HEAD')
        self.put(wt/'sample.txt','new');self.run_cmd('git','-C',wt,'add','--','sample.txt')
        self.run_cmd('git','-C',wt,'-c','user.name=CES','-c','user.email=ces@example.invalid','commit','-m','T1')
        self.assertEqual((app/'sample.txt').read_text(encoding='utf-8'),'old')
        self.run_cmd('git','-C',app,'worktree','remove',wt)
        self.assertFalse(wt.exists())
        self.run_cmd('git','-C',app,'rev-parse','fix/T1')
    @unittest.skipIf(os.name=='nt','production Windows installer is tested directly above')
    def test_non_windows_cli_apply_refused(self):
        self.put(self.target/'AGENTS.md','old')
        r=self.run_cmd(PY,REPO/'install.py','--target',self.target,'--apply',ok=False)
        self.assertNotEqual(r.returncode,0);self.assertEqual((self.target/'AGENTS.md').read_text(encoding='utf-8'),'old')
if __name__=='__main__':unittest.main()
