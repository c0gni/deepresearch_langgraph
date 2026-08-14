import json

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

def dict_to_markup(
    d: dict,
    indent: int = 0,
    max_depth: int = 3,
    max_list_items: int = 10,
) -> str:
    """Dict -> Rich markup string with depth and list length control."""
    prefix = "  " * indent
    lines = []

    if indent >= max_depth:
        return f"{prefix}[dim]… (max depth {max_depth})[/dim]"

    for k, v in d.items():
        if isinstance(v, dict):
            lines.append(f"{prefix}[bold][blue]{k}[/blue][/bold]")
            lines.append(dict_to_markup(v, indent + 1, max_depth, max_list_items))
        elif isinstance(v, list):
            lines.append(f"{prefix}[bold][green]{k}:[/bold] [{len(v)} items]")
            if len(v) > max_list_items:
                for i, item in enumerate(v[:max_list_items]):
                    if isinstance(item, dict):
                        lines.append(f"{prefix}  [{i}]")
                        lines.append(dict_to_markup(item, indent + 2, max_depth, max_list_items))
                    else:
                        lines.append(f"{prefix}  - {item}")
                lines.append(
                    f"{prefix}  [dim]… and {len(v) - max_list_items} more[/dim]"
                )
            else:
                for i, item in enumerate(v):
                    if isinstance(item, dict):
                        lines.append(f"{prefix}  [{i}]")
                        lines.append(dict_to_markup(item, indent + 2, max_depth, max_list_items))
                    else:
                        lines.append(f"{prefix}  - {item}")
        else:
            lines.append(f"{prefix}[bold]{k}:[/bold] {v}")
    return "\n".join(lines)

def _summarize_value(v) -> str:
    """Return a compact summary of a value for checkpoint state display."""
    if isinstance(v, dict):
        return f"dict({len(v)} keys)"
    if isinstance(v, list):
        return f"list({len(v)} items)"
    if isinstance(v, str) and len(v) > 80:
        return f"str({len(v)} chars): {v[:80]}…"
    return repr(v)


def _show_checkpoint(chunk: dict, step: int) -> None:
    """Display a checkpoint chunk: next nodes + state summary."""
    next_nodes = chunk.get("next", [])
    values = chunk.get("values", {})

    lines = [f"[bold]step {step}[/bold]"]
    lines.append(
        f"[bold cyan]next:[/bold cyan] {', '.join(next_nodes) if next_nodes else '(end)'}"
    )
    lines.append("")
    lines.append("[bold]state:[/bold]")
    for k, v in values.items():
        lines.append(f"  [bold]{k}:[/bold] {_summarize_value(v)}")

    show_markup("\n".join(lines), title="checkpoint", border_style="blue")


def _show_task(chunk: dict) -> None:
    """Display a task chunk: node name + input keys."""
    name = chunk.get("name", "?")
    inp = chunk.get("input", {})
    keys = list(inp.keys()) if isinstance(inp, dict) else [type(inp).__name__]

    show_markup(
        f"[bold]node:[/bold] {name}\n[bold]input keys:[/bold] {keys}",
        title="task",
        border_style="green",
    )


def _show_task_result(chunk: dict) -> None:
    """Display a task_result chunk: node name + result keys + interrupts."""
    name = chunk.get("name", "?")
    result = chunk.get("result", {})
    interrupts = chunk.get("interrupts", [])

    lines = [f"[bold]node:[/bold] {name}"]
    if interrupts:
        lines.append(f"[bold red]⏸ interrupt:[/bold red] {interrupts}")
    if isinstance(result, dict):
        lines.append(f"[bold]result keys:[/bold] {list(result.keys())}")

    show_markup("\n".join(lines), title="task_result", border_style="yellow")


def show_graph_chunk(chunk: dict, *, step: int = 0) -> None:
    """Route a debug-stream chunk to the right formatter by type."""
    kind = chunk.get("type", "unknown")
    if kind == "checkpoint":
        _show_checkpoint(chunk, step)
    elif kind == "task":
        _show_task(chunk)
    elif kind == "task_result":
        _show_task_result(chunk)
    else:
        show_markup(dict_to_markup(chunk), title=f"chunk [{kind}]")


def show_graph(stream, *, max_chunks: int | None = None) -> None:
    """Consume a LangGraph debug stream, display each chunk with step counter."""
    step = 0
    for i, chunk in enumerate(stream):
        if chunk.get("type") == "checkpoint":
            step += 1
        show_graph_chunk(chunk, step=step)
        if max_chunks is not None and i + 1 >= max_chunks:
            console.print(f"[dim]… stopped after {max_chunks} chunks[/]")
            break


def show_graph_normal(stream, *, max_chunks: int | None = None) -> None:
    """Consume a LangGraph values/updates stream, display each chunk as a panel."""
    for i, chunk in enumerate(stream):
        show_markup(dict_to_markup(chunk), title=f"chunk {i}")
        if max_chunks is not None and i + 1 >= max_chunks:
            console.print(f"[dim]… stopped after {max_chunks} chunks[/]")
            break

def format_message_content(message):
    """Convert message content to displayable string"""
    parts = []
    tool_calls_processed = False

    # Handle main content
    if isinstance(message.content, str):
        parts.append(message.content)
    elif isinstance(message.content, list):
        # Handle complex content like tool calls (Anthropic format)
        for item in message.content:
            if item.get("type") == "text":
                parts.append(item["text"])
            elif item.get("type") == "tool_use":
                parts.append(f"\n🔧 Tool Call: {item['name']}")
                parts.append(f"   Args: {json.dumps(item['input'], indent=2)}")
                parts.append(f"   ID: {item.get('id', 'N/A')}")
                tool_calls_processed = True
    else:
        parts.append(str(message.content))

    # Handle tool calls attached to the message (OpenAI format) - only if not already processed
    if not tool_calls_processed and hasattr(message, "tool_calls") and message.tool_calls:
        for tool_call in message.tool_calls:
            parts.append(f"\n🔧 Tool Cajll: {tool_call['name']}")
            parts.append(f"   Args: {json.dumps(tool_call['args'], indent=2)}")
            parts.append(f"   ID: {tool_call['id']}")

    return "\n".join(parts)


def format_messages(messages):
    """Format and display a list of messages with Rich formatting"""
    for m in messages:
        msg_type = m.__class__.__name__.replace("Message", "")
        content = format_message_content(m)

        if msg_type == "Human":
            console.print(Panel(content, title="🧑 Human", border_style="blue"))
        elif msg_type == "Ai":
            console.print(Panel(content, title="🤖 Assistant", border_style="green"))
        elif msg_type == "Tool":
            console.print(Panel(content, title="🔧 Tool Output", border_style="yellow"))
        else:
            console.print(Panel(content, title=f"📝 {msg_type}", border_style="white"))


def format_message(messages):
    """Alias for format_messages for backward compatibility"""
    return format_messages(messages)


def show_prompt(prompt_text: str, title: str = "Prompt", border_style: str = "blue"):
    """
    Display a prompt with rich formatting and XML tag highlighting.

    Args:
        prompt_text: The prompt string to display
        title: Title for the panel (default: "Prompt")
        border_style: Border color style (default: "blue")
    """
    # Create a formatted display of the prompt
    formatted_text = Text(prompt_text)
    formatted_text.highlight_regex(r"<[^>]+>", style="bold blue")  # Highlight XML tags
    formatted_text.highlight_regex(r"##[^#\n]+", style="bold magenta")  # Highlight headers
    formatted_text.highlight_regex(r"###[^#\n]+", style="bold cyan")  # Highlight sub-headers

    # Display in a panel for better presentation
    console.print(
        Panel(
            formatted_text,
            title=f"[bold green]{title}[/bold green]",
            border_style=border_style,
            padding=(1, 2),
        )
    )


# w prompts_view.py (obok show_prompt):
def show_markup(text: str, title: str = "Panel", border_style: str = "blue"):
    """Display text WITH Rich markup in a Panel."""
    console.print(
        Panel(
            Text.from_markup(text),
            title=f"[bold green]{title}[/bold green]",
            border_style=border_style,
            padding=(1, 2),
        )
    )
