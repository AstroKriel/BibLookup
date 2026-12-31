## { MODULE

##
## === DEPENDENCIES
##

## personal
from huginn import (
    cmd_args,
    manage_cli,
    manage_log,
)

## local
from bib_lookup import input_value_types
from bib_lookup.cmds import lookup

##
## === COMMAND TABLE
##

_LOOKUP_CMD = manage_cli.Command(
    name="lookup",
    description=
    "show the entries SciX, doi.org, and arXiv hold for one paper; asks for the paper when it is not given",
    fn=lookup.lookup,
    args=[
        cmd_args.PositionalArgument(
            param_name="identifier",
            description=
            "arXiv id, e.g. `2006.10256`, or DOI, e.g. `10.1038/s41586-020-2649-2`, exactly as it is",
            input_value_type=input_value_types.InputValueTypes.PAPER_IDENTIFIER,
            allowed_num_input_values=cmd_args.AllowedNumInputValues.ZERO_OR_ONE,
        ),
    ],
)

_LOOKUP_GROUP = manage_cli.CommandGroup(
    title="Lookup",
    cmds=[
        _LOOKUP_CMD,
    ],
)

COMMAND_LINE_TOOL = manage_cli.CommandLineTool(
    name="bib_lookup",
    description="look up a paper by its arXiv id or DOI, and show the BibTeX entry each source holds",
    cmd_groups=[
        _LOOKUP_GROUP,
    ],
)

##
## === ENTRY POINT
##


def main() -> None:
    log_file_path = manage_log.get_home_log_file_path(tool_name=COMMAND_LINE_TOOL.name)
    manage_log.set_log_file_path(log_file_path=log_file_path)
    manage_cli.run_cli(command_line_tool=COMMAND_LINE_TOOL)


## } MODULE
