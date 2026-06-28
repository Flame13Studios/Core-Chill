import os
import sys
import time
import platform
import subprocess
import signal
from typing import Dict, Any, Tuple

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
except ImportError:
    print("Dependency Missing: Please execute 'pip install rich' before launching.")
    sys.exit(1)

# Thermal Management Thresholds
STRESS_THRESHOLD_PCT: float = 75.0  
COOLING_POWER_LIMIT: str = "70"     
NORMAL_POWER_LIMIT: str = "100"     

class CoreChillEngine:
    """
    Cross-platform Software-Defined Cooling Engine that monitors local hardware 
    environments and executes platform-specific thermal throttling pipelines natively.
    """
    def __init__(self) -> None:
        self.console: Console = Console()
        self.os_type: str = platform.system()
        self.cooling_active: bool = False  
        self.throttled_mac_pids: list = []  
        
        # Register operating system level signal intercepts for graceful termination
        signal.signal(signal.SIGINT, self._handle_system_exit_signal)
        signal.signal(signal.SIGTERM, self._handle_system_exit_signal)
        
    def check_environment(self) -> str:
        """Identifies the host platform and verifies execution environment compatibility."""
        if self.os_type == "Windows":
            return "Windows NT NATIVE Environment"
        elif self.os_type == "Darwin":
            return "macOS Apple Darwin NATIVE Environment"
        else:
            return f"Unsupported Architecture: {self.os_type}"

    def get_cpu_metrics(self) -> Dict[str, Any]:
        """Safely extracts cross-platform CPU utilization metrics using psutil."""
        try:
            import psutil
        except ImportError:
            self.console.print("[bold red]Critical Error: 'psutil' library missing.[/bold red]")
            sys.exit(1)
            
        overall_load: float = psutil.cpu_percent(interval=None)
        core_count_logical: int = psutil.cpu_count(logical=True) or 0
        core_count_physical: int = psutil.cpu_count(logical=False) or 0
        
        return {
            "overall_load": overall_load,
            "logical_cores": core_count_logical,
            "physical_cores": core_count_physical
        }

    def execute_windows_throttle(self, power_percentage: str) -> Tuple[bool, str]:
        """Issues low-level powercfg commands to change Maximum Processor State on Windows."""
        SCHEME_ACTIVE: str = "SCHEME_CURRENT"
        SUB_PROCESSOR: str = "54533251-82be-4824-96c1-47b60b740d00"
        PRO_MAX: str = "bc5038f7-23e0-4960-96d3-3364412a2e2d"
        
        try:
            subprocess.run(["powercfg", "/setacvalueindex", SCHEME_ACTIVE, SUB_PROCESSOR, PRO_MAX, power_percentage], check=True, capture_output=True)
            subprocess.run(["powercfg", "/setdcvalueindex", SCHEME_ACTIVE, SUB_PROCESSOR, PRO_MAX, power_percentage], check=True, capture_output=True)
            subprocess.run(["powercfg", "/setactive", SCHEME_ACTIVE], check=True, capture_output=True)
            return True, f"Set processor cap to {power_percentage}%"
        except subprocess.CalledProcessError:
            return False, "Permission Denied. Run terminal as Administrator."
        except Exception as error:
            return False, f"Error: {str(error)}"

    def execute_mac_throttle(self, activate_cooling: bool) -> Tuple[bool, str]:
        """Uses native macOS shell commands to shift heavy processing load priorities."""
        try:
            if activate_cooling:
                find_target = "ps -eo pid,pcpu -r | grep -v PID | head -n 1 | awk '{print $1}'"
                target_pid = subprocess.check_output(find_target, shell=True).decode().strip()
                
                if target_pid and target_pid not in self.throttled_mac_pids:
                    subprocess.run(["renice", "+20", "-p", target_pid], check=True, capture_output=True)
                    self.throttled_mac_pids.append(target_pid)
                    return True, f"Reprioritized stress process PID [{target_pid}] to slow lane."
                return True, "No high-load processes found to throttle."
            else:
                for pid in self.throttled_mac_pids:
                    subprocess.run(["renice", "0", "-p", pid], check=True, capture_output=True)
                self.throttled_mac_pids.clear()
                return True, "Restored all native process lane velocities."
        except subprocess.CalledProcessError:
            return False, "Sudo Permission Required on macOS to modify system-wide process lanes."

    def restore_system_defaults(self) -> None:
        """Emergency cleanup sequence to guarantee the machine is left at full performance speed."""
        if self.cooling_active:
            self.console.print("\n[bold yellow]⚠️ [DEAD MAN SWITCH DETECTED]: Restoring native hardware performance...[/bold yellow]")
            if self.os_type == "Windows":
                self.execute_windows_throttle(NORMAL_POWER_LIMIT)
            elif self.os_type == "Darwin":
                self.execute_mac_throttle(activate_cooling=False)
            self.cooling_active = False
            self.console.print("[bold green]✅ SUCCESS: Hardware boundaries cleared cleanly.[/bold green]\n")

    def _handle_system_exit_signal(self, signum: int, frame: Any) -> None:
        """Intercepts OS-level termination flags to force emergency hardware remediation."""
        self.restore_system_defaults()
        sys.exit(0)

    def manage_thermal_state(self, current_load: float) -> str:
        """Evaluates hardware loads and triggers platform-specific cooling pipelines automatically."""
        if self.os_type == "Windows":
            if current_load >= STRESS_THRESHOLD_PCT and not self.cooling_active:
                success, msg = self.execute_windows_throttle(COOLING_POWER_LIMIT)
                if success: self.cooling_active = True
                return f"[bold red]⚠️ THERMAL SPIKE![/bold red] {msg} -> [❄️ COOLING ACTIVE]"
            elif current_load < STRESS_THRESHOLD_PCT and self.cooling_active:
                success, msg = self.execute_windows_throttle(NORMAL_POWER_LIMIT)
                if success: self.cooling_active = False
                return f"[bold green]✅ COOLDOWN COMPLETE:[/bold green] {msg} -> [🔥 MAXIMUM PERFORMANCE]"

        elif self.os_type == "Darwin":
            if current_load >= STRESS_THRESHOLD_PCT:
                success, msg = self.execute_mac_throttle(activate_cooling=True)
                self.cooling_active = True
                return f"[bold red]⚠️ MAC THERMAL PROTECTION:[/bold red] {msg}"
            elif current_load < STRESS_THRESHOLD_PCT and self.cooling_active:
                success, msg = self.execute_mac_throttle(activate_cooling=False)
                self.cooling_active = False
                return f"[bold green]✅ MAC STABILIZED:[/bold green] {msg}"

        return "[green]System Operating Within Safe Parameters[/green]" if not self.cooling_active else "[bold red]Cooling Engine Managing Hardware Output...[/bold red]"

    def run_monitoring_loop(self) -> None:
        """Spins up a continuous telemetry observation pipeline to track core metrics."""
        env_status: str = self.check_environment()
        
        if "Unsupported" in env_status:
            self.console.print(Panel(f"[bold red]❌ ENGINE DEPLOYMENT ABORTED[/bold red]\n\n{env_status}"))
            return

        self.console.print(Panel(
            f"[bold cyan]❄️ CORE-CHILL PLATFORM-AGNOSTIC ENGINE ACTIVE[/bold cyan]\n\n"
            f"Host Engine Target: [yellow]{env_status}[/yellow]\n"
            f"Throttling Method: [green]{'powercfg hardware limits' if self.os_type == 'Windows' else 'scheduling lane priority'}[/green]",
            title="🔒 CORE-CHILL PROD BOOT"
        ))
        
        time.sleep(1.0)

        try:
            while True:
                metrics: Dict[str, Any] = self.get_cpu_metrics()
                load_val: float = metrics["overall_load"]
                engine_action: str = self.manage_thermal_state(load_val)
                
                telemetry_table = Table(show_header=True, header_style="bold magenta", expand=True)
                telemetry_table.add_column("Hardware Metric Identifier", style="dim")
                telemetry_table.add_column("Current System Value", justify="right")
                
                load_color: str = "green" if load_val < 50.0 else "yellow" if load_val < STRESS_THRESHOLD_PCT else "bold red"
                cooling_status_str: str = "[bold red]ACTIVE[/bold red]" if self.cooling_active else "[green]INACTIVE[/green]"
                
                telemetry_table.add_row("Operating System Kernel", f"[cyan]{self.os_type}[/cyan]")
                telemetry_table.add_row("Physical/Logical Cores", f"{metrics['physical_cores']} / {metrics['logical_cores']}")
                telemetry_table.add_row("Total CPU Capacity Strain", f"[{load_color}]{load_val:.1f}%[/{load_color}]")
                telemetry_table.add_row("Core-Chill Action State", cooling_status_str)
                telemetry_table.add_row("Engine Pipeline Logs", engine_action)
                
                self.console.clear()
                self.console.print(Panel(telemetry_table, title="📊 LIVE UNIVERSAL THERMAL TELEMETRY LAYER"))
                
                time.sleep(5)
                
        finally:
            # The Ultimate Safeguard: If the loop breaks for ANY reason, reset the system values
            self.restore_system_defaults()

def main() -> None:
    engine = CoreChillEngine()
    engine.run_monitoring_loop()

if __name__ == "__main__":
    main()