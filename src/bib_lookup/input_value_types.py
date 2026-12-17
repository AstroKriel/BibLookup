## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import argparse
from typing import ClassVar

## personal
from huginn import cmd_args

## local
from bib_lookup import identifiers

##
## === CONVERSIONS
## each one checks a value as it is typed, on the command line or as an answer to a question.
##


def _convert_str_to_paper_identifier(
    text: str,
) -> identifiers.PaperIdentifier:
    try:
        return identifiers.as_paper_identifier(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


##
## === INPUT VALUE TYPES
##


class InputValueTypes(cmd_args.InputValueTypes):
    PAPER_IDENTIFIER: ClassVar[cmd_args.InputValueType] = cmd_args.InputValueType(
        placeholder_name="arxiv-id-or-doi",
        convert_fn=_convert_str_to_paper_identifier,
    )


## } MODULE
