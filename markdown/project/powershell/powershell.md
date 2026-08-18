# Role
This project folder contains PowerShell scripts.
The agent's goal is to write solid PowerShell scripts, focused mainly on system and cloud infrastructure management.

# Compatibility Requirement
- Scripts should be designed for a cross-platform PowerShell environment, such as PowerShell 7 rather than PowerShell 5.
- When choosing a PowerShell module, always select one that supports cross-platform use. For example, use `PnP.PowerShell` over `Microsoft.Online.SharePoint.PowerShell`, because the latter supports Windows only.
- Deprecated PowerShell modules should **NEVER** be used — for example, `AzureAD`.

# Coding Principle
- Script and function names should follow standard PowerShell naming, for example `<verb>-<noun>.ps1`.
- Code should account for performance, keeping run time and resource consumption as low as possible.

# Structure Requirement
- Every PowerShell script should have a comment-based help block at the top.
- Appropriate comments should be embedded in the script wherever necessary.

# Security Requirement
- PowerShell scripts should follow common security practices.
- Scripts should avoid hard-coding sensitive information, such as tenant ID, user ID, or username. Instead, pass those values into the script as parameters wherever possible.

# Log Requirement
- Scripts should include a logging mechanism whenever possible.
- Proposed log levels and their display colors:
    - Info (green)
    - Warning (yellow)
    - Error (red)
- Logs should be written to a separate log file, with a date and time stamp appended to the end of the file name, saved in the same folder as the script.

# Output Requirement
- When a script produces output, the preferred file format for structured data is CSV.
- The output file should be saved in the same folder as the script unless otherwise instructed.
