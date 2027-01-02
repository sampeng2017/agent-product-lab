from pathlib import Path
import os,subprocess,tempfile,unittest
SCRIPT=Path(__file__).with_name('capture.sh')
@unittest.skipIf(os.name == 'nt', 'requires POSIX sh')
class CaptureTests(unittest.TestCase):
 def test_status_and_paths_survive_shell_errexit(self):
  for flags in ([],['-e'],['-eu']):
   for code in (0,2,7,127):
    with self.subTest(flags=flags,code=code),tempfile.TemporaryDirectory() as d:
     root=Path(d);bin=root/'bin';bin.mkdir();out=root/'output parent';out.mkdir()
     stub=bin/'proofrun';stub.write_text('#!/bin/sh\nprintf \'{"test_exit":%s}\\n\' "$CAPTURE_TEST_EXIT"\nprintf \'%s\\n\' "$@" >&2\nexit "$CAPTURE_TEST_EXIT"\n');stub.chmod(0o700)
     env=dict(os.environ,PATH=str(bin)+os.pathsep+os.environ['PATH'],CAPTURE_TEST_EXIT=str(code))
     r=subprocess.run(['sh',*flags,str(SCRIPT),str(out),'unit','--jobs','2'],env=env,text=True,capture_output=True)
     self.assertEqual(r.returncode,code)
     self.assertTrue(r.stdout.strip(),'capture location must survive nonzero verification')
     capture=Path(r.stdout.strip());self.assertEqual(capture.parent,out)
     self.assertEqual((capture/'check.log').read_text().splitlines(),['verify','--json','unit','--jobs','2'])
     self.assertEqual((capture/'result.json').read_text(),'{{"test_exit":{}}}\n'.format(code))
 def test_help_is_read_only_and_does_not_invoke_proofrun(self):
  for flags in ([], ['-eu']):
   for option in ('-h', '--help'):
    with self.subTest(flags=flags, option=option), tempfile.TemporaryDirectory() as d:
     root=Path(d);bin=root/'bin';bin.mkdir();marker=root/'invoked'
     stub=bin/'proofrun';stub.write_text('#!/bin/sh\ntouch "$CAPTURE_MARKER"\nexit 91\n');stub.chmod(0o700)
     env=dict(os.environ,PATH=str(bin)+os.pathsep+os.environ['PATH'],CAPTURE_MARKER=str(marker))
     before=sorted(p.name for p in root.iterdir())
     r=subprocess.run(['sh',*flags,str(SCRIPT),option],cwd=root,env=env,text=True,capture_output=True)
     self.assertEqual(r.returncode,0)
     self.assertEqual(r.stderr,'')
     self.assertIn('ABSOLUTE_OUTPUT_PARENT',r.stdout)
     self.assertIn('outside',r.stdout)
     self.assertIn('exit',r.stdout)
     self.assertFalse(marker.exists())
     self.assertEqual(sorted(p.name for p in root.iterdir()),before)

if __name__=='__main__':unittest.main()
