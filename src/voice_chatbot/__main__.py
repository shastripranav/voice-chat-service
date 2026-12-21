"""Print an editable setup template without loading credentials."""

import argparse

from voice_chatbot.config import KEY_LABELS, SERVICE_STAGES, VoiceChatConfig


def settings_template() -> str:
    """Use declared field defaults only. Never instantiate the settings object."""
    lines = []
    for field, stage in SERVICE_STAGES.items():
        lines.append(f"# {stage.selector}")
        for service, label in stage.options.items():
            lines.append(f"# {label} = {service}")
        lines.extend([f"{field.upper()}=mock", ""])

    for field, label in KEY_LABELS.items():
        lines.append(f"# {label}")
        lines.append(f"# {field.removesuffix('_key').upper()}_API_KEY=")

    lines.extend(["", "# Optional settings. Uncomment the values you wish to override."])
    for name, field in VoiceChatConfig.model_fields.items():
        if name not in SERVICE_STAGES and not name.endswith("_api_key"):
            lines.append(f"# {name.upper()}={field.default}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", action="store_true", help="Print the full settings template")
    if parser.parse_args().example:
        print(settings_template())
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
