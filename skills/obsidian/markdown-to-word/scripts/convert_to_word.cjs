const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync } = require('child_process');

function printHelp() {
  console.log(`
Usage: node convert_to_word.cjs --input <markdown_file> [--outdir <output_directory>]

Arguments:
  --input    Path to the input Markdown file (required)
  --outdir   Directory to save the generated DOCX file (optional, defaults to input file's directory)
`);
}

function parseArgs() {
  const args = {};
  for (let i = 2; i < process.argv.length; i++) {
    const arg = process.argv[i];
    if (arg === '--input') {
      args.input = process.argv[++i];
    } else if (arg === '--outdir') {
      args.outdir = process.argv[++i];
    } else if (arg === '--help') {
      printHelp();
      process.exit(0);
    }
  }
  return args;
}

function checkPandoc() {
  try {
    execSync('pandoc --version', { stdio: 'ignore' });
  } catch (e) {
    console.error('Error: pandoc is not installed or not in the PATH.');
    console.error('Please install pandoc to use this skill.');
    process.exit(1);
  }
}

function main() {
  const args = parseArgs();

  if (!args.input) {
    console.error('Error: --input argument is required.');
    printHelp();
    process.exit(1);
  }

  const inputFile = path.resolve(args.input);
  if (!fs.existsSync(inputFile)) {
    console.error(`Error: Input file not found: ${inputFile}`);
    process.exit(1);
  }

  const inputDir = path.dirname(inputFile);
  const fileName = path.basename(inputFile, path.extname(inputFile));
  
  const outputDir = args.outdir ? path.resolve(args.outdir) : inputDir;
  
  if (!fs.existsSync(outputDir)) {
    try {
      fs.mkdirSync(outputDir, { recursive: true });
    } catch (e) {
      console.error(`Error: Could not create output directory: ${outputDir}`);
      process.exit(1);
    }
  }

  const outputFile = path.join(outputDir, `${fileName}.docx`);
  let tempFilePath = null;

  try {
    console.log(`Reading '${inputFile}'...`);
    let content = fs.readFileSync(inputFile, 'utf8');

    // Remove BOM if present
    if (content.charCodeAt(0) === 0xFEFF) {
      content = content.slice(1);
    }

    // Regex to match YAML frontmatter at the beginning of the file
    // Matches: ^--- (start of file), followed by content, ending with \n---
    const frontmatterRegex = /^---\s*[\r\n]+([\s\S]*?)[\r\n]+---\s*[\r\n]*/;
    
    if (frontmatterRegex.test(content)) {
        console.log('YAML frontmatter detected. Removing for conversion...');
        content = content.replace(frontmatterRegex, '');
    }

    // Create a temporary file
    const tempDir = os.tmpdir();
    const tempFileName = `markdown_convert_${Date.now()}_${Math.floor(Math.random() * 1000)}.md`;
    tempFilePath = path.join(tempDir, tempFileName);

    fs.writeFileSync(tempFilePath, content, 'utf8');
    
    console.log(`Converting to '${outputFile}'...`);

    // Construct pandoc command using the temp file
    // -f gfm: Input format (GitHub Flavored Markdown) for better compatibility (tables, etc.)
    // -t docx: Output format
    // --standalone: Produce a standalone document
    // --resource-path: valid path to resolve relative images
    const command = `pandoc "${tempFilePath}" -o "${outputFile}" -f gfm -t docx --standalone --resource-path "${inputDir}"`;
    
    execSync(command, { stdio: 'inherit' });
    
    console.log('Conversion successful!');
    console.log(`Output saved to: ${outputFile}`);

  } catch (e) {
    console.error('Error during conversion:');
    console.error(e.message);
    process.exit(1);
  } finally {
    // Cleanup temp file
    if (tempFilePath && fs.existsSync(tempFilePath)) {
        try {
            fs.unlinkSync(tempFilePath);
        } catch (cleanupError) {
            console.error(`Warning: Could not remove temporary file: ${tempFilePath}`);
        }
    }
  }
}

checkPandoc();
main();