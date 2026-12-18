"""R5 serial routing and upload size tests. No VM, network or credentials."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch


TOOLS = Path(__file__).resolve().parent


class ConsoleTest(unittest.TestCase):
    def invoke(self, port, filename):
        script = str(TOOLS / 'vm-console.py')
        args = [script, '--preview10', '--port', str(port), '--verify-upload',
                '--upload', str(TOOLS / filename)]
        with patch('sys.argv', args), patch('qa_preview9.checked_vm', return_value={'boot': 'live'}) as vm, \
                patch('socket.create_connection') as connect, redirect_stderr(StringIO()):
            sock = connect.return_value.__enter__.return_value
            sock.recv.return_value = b''
            with self.assertRaises(SystemExit) as ex:
                runpy.run_path(script, run_name='__main__')
        if ex.exception.code == 2:
            connect.assert_not_called()
            return None
        self.assertEqual(ex.exception.code, 3)  # Mock serial peer never returns a checksum.
        vm.assert_called_once_with(preview10=True, r2=False, r3=port - 58196)
        self.assertEqual(connect.call_args.args[0], ('127.0.0.1', port))
        return sock.sendall.call_args.args[0]

    def test_routes(self):
        for port in (58232, 58233):
            for name in ('qa-p10-live.sh', 'qa-autoinstall.py', 'qa-dev24-installed.py'):
                with self.subTest(port=port, name=name):
                    payload = self.invoke(port, name)
                    self.assertLessEqual(len(payload), 3801)
                    self.assertEqual(payload.count(b'\n'), 1)
                    self.assertTrue(payload.endswith(b' && sha256sum /tmp/customos-qa/' + name.encode() + b'\n'))

    def test_rejects_other_vm_and_oversize(self):
        self.assertIsNone(self.invoke(58225, 'qa-p10-live.sh'))
        with patch('pathlib.Path.read_bytes', return_value=bytes(3000)), \
                patch('gzip.compress', return_value=bytes(3000)):
            self.assertIsNone(self.invoke(58232, 'qa-p10-live.sh'))
