# Role
This project folder contains PowerShell script.
The agent goal is to write solid script PowerShell script, mainly focus on system / cloud infrastrucuture management.

# Compatability Requirement
- The output script should be designed for cross-platofrm PowerShell environment, such as PowerShell 7 instead of PowerShell 5.
- When choosing PowerShell module, always select module that is cross-platform supported. Example, choose to use `PnP.PowerShell` over `Microsoft.Online.SharePoint.PowerShell` because it only supports Windows OS.
- Deprecated PowerShell module should **NEVER** be used. For example, `AzureAD`.

# Coding Principal
- PowerShell name and function should follow standard PowerShell. For example, `<verb>-<noun>.ps1`
- Code should consider performance, trying to achieve short run time and resouce consumption as much as possible.

# Structure Requirement
- All PowerShell script should have a comment-based help block at the top.
- Proper comment should be embedded in the script whereever necessary.

# Security Requirement
- The PowerShell script should follow common security protocal.
- The script should avoide hard-code senstiive information into the coding, such as teant id, user id, username, etc. Instead, it should be parsed into the script using parameter as much as possible.

# Log Requirement
- Script should have log mechanism when possible.
- Proposed log level and their displaying color:
    - Info (green)
    - Warning (yellow)
    - Error (red)
- Log files should be saved into a seperate log file with date and time stamp appended the end of the file, and in the same folder of the script.

# Output Requirement
- When a output is required for the script, prefered file format is CSV for strucutured data.
- Output file should be save in the same folder as the script unless otherwise instructured.
