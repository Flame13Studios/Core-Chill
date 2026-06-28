\# ❄️ Core-Chill: Cross-Platform Software-Defined Cooling Engine



Core-Chill is an offline, zero-dependency systems automation utility designed to mitigate hardware thermal degradation. By establishing real-time telemetry observation loops, the engine continuously assesses CPU utilization capacity. Upon detecting intense processing strains, it executes platform-specific kernel throttling pipelines natively to lower electrical draw and cool the host computer safely.



\## 🚀 Key Systems Architecture

\* \*\*Cross-Platform Kernel Detection:\*\* Introspects the underlying runtime engine architecture to safely isolate Windows NT logic from macOS Apple Darwin environments.

\* \*\*Software-Defined Thermal Throttling:\*\* \* \*\*Windows:\*\* Dynamically caps AC/DC maximum processor states via native `powercfg` subprocess manipulation.

&#x20; \* \*\*macOS:\*\* Re-allocates scheduling priorities of high-load execution threads utilizing native `renice` lane shifting.

\* \*\*Zero Cloud Dependency:\*\* Operates 100% locally on raw machine hardware registers without external telemetry tracking, cloud APIs, or user data footprint exposure.



\## 📁 Repository Map

\* `chill.py` - Core multi-platform hardware monitoring and cooling execution engine.

\* `run\_chill.bat` - Automation script to prompt for administrative privileges and launch the system loop on Windows.

