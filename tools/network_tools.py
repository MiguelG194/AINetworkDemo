
import ipaddress
import json
from smolagents import tool


def create_network_tools(hosts):

    # -------------------------
    # Host management functions
    # -------------------------

    def get_machine(host_name: str):
        """Retrieve a registered machine connection."""
        machine = hosts.get(host_name)

        if machine is None:
            raise ValueError(f"Unknown host: {host_name}")

        return machine

    def read_host_interfaces(host_name: str):
        """Retrieve and parse a host's interface configuration."""
        machine = get_machine(host_name)

        result = machine.execute_command("ip -j addr show")

        if result["exit_code"] != 0:
            raise RuntimeError(
                f"Could not retrieve interfaces for {host_name}: "
                f"{result['error']}"
            )

        return json.loads(result["output"])

    def get_host_ipv4_addresses(host_name: str):
        """Get non-loopback IPv4 addresses assigned to a host."""
        interfaces = read_host_interfaces(host_name)

        addresses = []

        for interface in interfaces:
            for address in interface.get("addr_info", []):
                if address.get("family") != "inet":
                    continue

                ip = address.get("local")

                if ip and ip != "127.0.0.1":
                    addresses.append(ip)

        return addresses

    # -------------------------
    # Host management tools
    # -------------------------

    @tool
    def get_available_hosts() -> list[str]:
        """
        List all registered hosts available for network troubleshooting.
        """
        return list(hosts.keys())

    @tool
    def get_available_ips() -> str:
        """
        Discover IPv4 addresses assigned to every registered host.

        Returns hostnames and their assigned IPv4 addresses.
        Use this to identify the destination IP before testing connectivity.
        """
        results = {}

        for host_name in hosts:
            try:
                results[host_name] = get_host_ipv4_addresses(host_name)
            except Exception as error:
                results[host_name] = f"Error: {error}"

        return json.dumps(results, indent=2)

    # -------------------------
    # Network diagnostic tools
    # -------------------------

    @tool
    def get_interfaces(host_name: str) -> str:
        """
        Retrieve network interfaces and their configurations.

        Includes interface name, state, MAC address, MTU,
        IPv4 addresses and IPv6 addresses.

        Args:
            host_name: Registered hostname, such as host-a.
        """
        interfaces = read_host_interfaces(host_name)
        return json.dumps(interfaces, indent=2)

    @tool
    def ping_host(host_name: str, destination: str) -> str:
        """
        Test IPv4 connectivity from a registered source host.

        The destination can be either:
        - A registered hostname, such as host-a.
        - An IPv4 address, such as 192.168.1.10.

        If a hostname is provided, its IPv4 address will be discovered
        automatically.

        Args:
            host_name: Registered source hostname.
            destination: Destination hostname or IPv4 address.
        """
        machine = get_machine(host_name)

        # Resolve destination hostname to an IPv4 address.
        try:
            destination_ip = str(ipaddress.IPv4Address(destination))

        except ipaddress.AddressValueError:
            if destination not in hosts:
                return (
                    f"Unknown destination '{destination}'. "
                    "Provide a registered hostname or IPv4 address."
                )

            try:
                destination_ips = get_host_ipv4_addresses(destination)
            except Exception as error:
                return f"Could not resolve {destination}: {error}"

            if not destination_ips:
                return f"No IPv4 addresses found for {destination}."

            destination_ip = destination_ips[0]

        result = machine.execute_command(
            f"ping -4 -c 3 -W 2 {destination_ip}"
        )

        if result["exit_code"] != 0:
            return (
                f"Ping to {destination_ip} was unsuccessful.\n"
                f"Output: {result['output']}\n"
                f"Error: {result['error']}"
            )

        return result["output"]

    return [
        get_available_hosts,
        get_available_ips,
        get_interfaces,
        ping_host,
    ]
