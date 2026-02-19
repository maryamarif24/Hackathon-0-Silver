"""Direct execution script for approved tasks.

Processes tasks in Approved folder without nested Claude Code session.
"""
import sys
from pathlib import Path
import frontmatter
import logging

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from mcp_server.server import MCPServer

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def process_approved_tasks():
    """Process all tasks in Approved folder."""
    approved_dir = project_root / "Approved"
    done_dir = project_root / "Done"
    done_dir.mkdir(exist_ok=True)

    # Initialize MCP server
    try:
        mcp_server = MCPServer()
        logging.info("MCP Server initialized")
    except Exception as e:
        logging.error(f"Failed to initialize MCP server: {e}")
        return

    # Get all task files
    task_files = list(approved_dir.glob("*.md"))
    task_files = [f for f in task_files if f.name != "README.md"]

    logging.info(f"Found {len(task_files)} approved tasks")

    for task_file in task_files:
        logging.info(f"\nProcessing: {task_file.name}")

        try:
            # Parse task file
            with open(task_file, 'r', encoding='utf-8') as f:
                post = frontmatter.load(f)

            metadata = post.metadata
            content = post.content

            # Determine task type and execute
            if 'email' in metadata.get('tags', []) or 'to:' in content:
                process_email_task(mcp_server, task_file, metadata, content)
            elif 'facebook' in metadata.get('tags', []) or 'message:' in content:
                process_facebook_task(mcp_server, task_file, metadata, content)
            else:
                logging.info(f"  → Task type not recognized, moving to Done")
                target = done_dir / task_file.name
                if target.exists():
                    target.unlink()
                task_file.rename(target)

        except Exception as e:
            logging.error(f"  → Error processing {task_file.name}: {e}")

def process_email_task(mcp_server, task_file, metadata, content):
    """Process email task."""
    logging.info("  → Email task detected")

    # Parse email parameters
    params = parse_email_params(content)

    if not params:
        logging.error("  → Failed to parse email parameters")
        return

    logging.info(f"  → To: {params['to']}")
    logging.info(f"  → Subject: {params['subject']}")

    try:
        # Send email via MCP server using call_tool
        result = mcp_server.call_tool('send_email', {
            'to': params['to'],
            'subject': params['subject'],
            'body': params['body']
        })

        if result.get('success'):
            logging.info(f"  → Email sent successfully")
        else:
            logging.error(f"  → Email failed: {result.get('error')}")
            return

        # Move to Done
        done_dir = task_file.parent.parent / "Done"
        target = done_dir / task_file.name
        if target.exists():
            target.unlink()
        task_file.rename(target)
        logging.info(f"  → Moved to Done")

    except Exception as e:
        logging.error(f"  → Failed to send email: {e}")

def process_facebook_task(mcp_server, task_file, metadata, content):
    """Process Facebook task."""
    logging.info("  → Facebook task detected")

    # Parse Facebook parameters
    params = parse_facebook_params(content)

    if not params:
        logging.error("  → Failed to parse Facebook parameters")
        return

    logging.info(f"  → Message: {params['message'][:50]}...")

    try:
        # Post to Facebook via MCP server using call_tool
        tool_args = {'message': params['message']}
        if params.get('link'):
            tool_args['link'] = params['link']

        result = mcp_server.call_tool('post_facebook_page', tool_args)

        if result.get('success'):
            logging.info(f"  → Posted successfully")
        else:
            logging.error(f"  → Post failed: {result.get('error')}")
            return

        # Move to Done
        done_dir = task_file.parent.parent / "Done"
        target = done_dir / task_file.name
        if target.exists():
            target.unlink()
        task_file.rename(target)
        logging.info(f"  → Moved to Done")

    except Exception as e:
        logging.error(f"  → Failed to post to Facebook: {e}")

def parse_email_params(content):
    """Parse email parameters from content."""
    params = {}

    # Content after frontmatter may have another --- section for email details
    lines = content.split('\n')
    in_header = False
    header_lines = []
    body_lines = []

    for i, line in enumerate(lines):
        if line.strip() == '---' and not in_header:
            in_header = True
            continue
        elif line.strip() == '---' and in_header:
            in_header = False
            body_lines = lines[i+1:]
            break
        elif in_header:
            header_lines.append(line)

    # Parse header
    for line in header_lines:
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()
            if key in ['to', 'subject']:
                params[key] = value

    # Get body
    if body_lines:
        params['body'] = '\n'.join(body_lines).strip()

    if 'to' in params and 'subject' in params and 'body' in params:
        return params

    return None

def parse_facebook_params(content):
    """Parse Facebook parameters from content."""
    params = {}

    # Try structured format (--- delimited)
    if '---' in content:
        parts = content.split('---')
        for part in parts:
            if 'message:' in part:
                for line in part.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        key = key.strip().lower()
                        value = value.strip()

                        if key in ['message', 'link']:
                            params[key] = value

    if 'message' in params:
        return params

    return None

if __name__ == '__main__':
    logging.info("=" * 60)
    logging.info("Processing Approved Tasks")
    logging.info("=" * 60)
    process_approved_tasks()
    logging.info("\nProcessing complete!")
