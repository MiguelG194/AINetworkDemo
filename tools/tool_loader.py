import ipaddress
from smolagents import tool


def build_agent_tools(machine_manager):

    def _run(host_name: str, command: str) -> str:
        machine = machine_manager.get(host_name)
        if machine is None:
            valid = ", ".join(machine_manager.list_names()) or "none"
            return f"Unknown host '{host_name}'. Configured hosts: {valid}"

        try:
            result = machine.execute_command(command)
            output = result.get("output", "")
            error = result.get("error", "")
            if output and error:
                return f"{output}\n{error}"
            return output or error or f"Exited with code {result.get('exit_code', 0)}."
        except Exception as exc:
            return f"Failed on '{host_name}': {exc}"

    @tool
    def list_hosts() -> str:
        """
        List all active host names available right now.
        Use to see which hosts can be inspected.
        """
        names = machine_manager.list_names()
        return ", ".join(names) if names else "No hosts configured."

    @tool
    def get_interfaces(host_name: str) -> str:
        """
        List network interfaces on a host, including interface names, MAC addresses,
        MTU, and operatonal states (UP or DOWN).
        Use to check a host's own MAC address, MTU, or whether an interface is UP/DOWN.

        Args:
            host_name: Name of the target host.
        """
        return _run(host_name, "ip -j link show")

    @tool
    def get_ip_addresses(host_name: str) -> str:
        """
        List IP addresses and subnet prefixes assigned to interfaces on a host.
        Use to inspect host IP configuration and compare subnets.

        Args:
            host_name: Name of the target host.
        """
        return _run(host_name, "ip -j addr show")

    @tool
    def get_routes(host_name: str) -> str:
        """
        List IPv4 routes, their destinations, gateways, and interfaces on a host.
        Use to determine how the host reaches another network.

        Args:
            host_name: Name of the target host.
        """
        return _run(host_name, "ip -j -4 route show")

    @tool
    def get_neighbors(host_name: str) -> str:
        """
        Inspect IPv4 ARP/neighbor table entries for other hosts on the network.
        Use to inspect learned remote IP-to-MAC mappings (not the host's own MAC address).

        Args:
            host_name: Name of the target host.
        """
        return _run(host_name, "ip -j -4 neigh show")

    @tool
    def ping_host(host_name: str, destination: str) -> str:
        """
        Test IPv4 connectivity from a host to a destination IPv4 address.
        Returns ping results, including packet loss.

        Args:
            host_name: Name of the source host running the ping.
            destination: IPv4 address of the destination.
        """
        try:
            destination = str(ipaddress.IPv4Address(destination))
        except ipaddress.AddressValueError:
            return "Invalid IPv4 address."

        return _run(host_name, f"ping -4 -c 3 -W 2 {destination}")

    return [
        list_hosts,
        get_interfaces,
        get_ip_addresses,
        get_routes,
        get_neighbors,
        ping_host,
    ]