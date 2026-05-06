---
name: powershell-guideline
description: A skill that provides guidelines for writing PowerShell scripts, including best practices. Use when a user wants to write a PowerShell script.
---

# PowerShell Scripting Guidelines
This skill offers comprehensive guidelines for writing effective and maintainable PowerShell scripts. It covers best practices, common pitfalls to avoid, and tips for improving script quality.

## PowerShell Version and Module
- **Version**: 
  - Prefer `PowerShell Core (7.x)` as this is multi-platform.
  - If not possible, write the script to support both `Windows PowerShell (5.1)` and `PowerShell Core (7.x)`to maximize compatibility across different environments.
- **Modules**: Use only widely adopted and actively maintained modules that are compatible with both versions.
  - **Example**: Use `Microsoft.Graph` module instead of `AzureAD` as it is deprecated.
  - **Example**: Avoid using `Microsoft.Online.SharePoint.PowerShell` as it is not multi-platform compatible. Use `PnP.PowerShell` instead.

## Coding Principles

### Format
- Always follow the best practices for `PowerShell` formatting, including consistent indentation (4 spaces), spacing, and line breaks to enhance readability.
- Include a header comment block at the beginning of the script with metadata such as author, date, description, and usage instructions.
- Use `param` block to define input parameters for the script, allowing for better modularity

### Dangerous Actions
- Ask for user confirmation for any action that modifies data.
  - Example: `Set-Mailbox`
  - Example: `Remove-ADUser`
- Avoid using `-Force` parameter unless absolutely necessary, and if used, ensure it is accompanied by a confirmation prompt.

### Comment
- Use comments to explain the purpose of complex code blocks, the reasoning behind certain decisions, and any non-obvious logic.
- Avoid over-commenting; the code should be self-explanatory where possible.

### Output Handling
- Preferred output file format is `csv` for structured data.

### Security
- Always follow least privilege principles when writing scripts. Avoid running scripts with elevated permissions unless absolutely necessary.
- Avoid hardcoding sensitive information such as credentials, API keys, or connection strings in the script. Instead, use secure methods for handling secrets, such as environment variables or secure vaults.

### Error Handling
- Implement robust error handling using `try-catch` blocks to gracefully handle exceptions and provide meaningful error messages.
- Consider using `throw` to propagate critical errors that cannot be handled within the script.

### Logging
- Implement logging to track the execution flow and capture important events or errors. Use `Write-Verbose`, `Write-Warning`, and `Write-Error` appropriately.
- Avoid using `Write-Host` for output, as it is not easily captured or redirected
- Consider using a logging framework or writing logs to a file for better traceability.
- Log files should contain timestamps and be stored in a consistent location.
- Color code for logging:
  - Info: Green
  - Warning: Yellow
  - Error: Red

### Miscellaneous
- Use progress bars for long-running operations to provide feedback to the user.

