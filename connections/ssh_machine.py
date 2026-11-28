from connections.base_machine import BaseMachine
import paramiko

class SSHMachine(BaseMachine):

    def __init__(self, hostname, username, password):
        self.hostname = hostname
        self.username = username
        self.password = password
        self.client = None

    def _is_connected(self) -> bool:
        if self.client is None:
            return False

        transport = self.client.get_transport()

        return transport is not None and transport.is_active()

    def connect(self):
        self.disconnect()

        client = paramiko.SSHClient()
        client.load_system_host_keys()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        client.connect(
            hostname=self.hostname,
            username=self.username,
            password=self.password,
            timeout=5,
        )

        self.client = client

    def execute_command(self, command: str) -> dict:

        if not self._is_connected():
            self.connect()

        stdin, stdout, stderr = self.client.exec_command(command)

        output = stdout.read().decode()
        error = stderr.read().decode()
        exit_code = stdout.channel.recv_exit_status()

        return {
            "output": output,
            "error": error,
            "exit_code": exit_code,
        }

    def disconnect(self):
        if self.client:
            self.client.close()
            self.client = None

