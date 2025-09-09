"""
An object that receives a stream of JSON data and parses it into a Python dictionary.
"""

"""
**IMPORTANT**: While working on the exercise, I found a python library that kinda trivializes the exercise: https://pypi.org/project/partial-json-parser/
from partial_json_parser import loads, Allow, STR, OBJ
result = loads('{"key": {"love" : "e', STR | OBJ) seems to be doing exactly what is asked.
I decided to not use it as I thought it was not the point of the exercise.

**Assumptions** :
- We consider a subset of JSON, where values consist solely of strings and objects (objects is interpreted as "JSON Objects").
    example : {
        "settings": {},
        "userData": {
            "profile": {}
        },
        "message": "Initialization complete"
        } is part of our subset.
- In the case where we have a valid key but the stream cuts just before we can see the type of the value, we don't return the key :
    parser.consume('{"foo":')
    parser.get()
    returns the following json : {}
- In the case where we have a valid key and an incomplete value which is a JSON object, we follow he same logic as globally (we return only complete keys and partial values).
    parser.consume('{"foo": {"foo" : "bar", "foot" : "ha')
    parser.get()
    returns the following json : {"foo" : {"foo" : "bar", "foot" : "ha"}}
    and
    parser.consume('{"foo": {"foo" : "bar", "fo')
    parser.get()
    returns the following json : {"foo" : {"foo" : "bar"}}
    and
    parser.consume('{"foo": {"foo"')
    parser.get()
    returns the following json : {"foo" : {}}
- Escape sequences in strings are not expected.
- Duplicate keys in objects are not expected.
"""

import json


class StreamingJsonParser:
    """
    An object that receives a stream of JSON data and parses it into a Python dictionary.
    This class is designed to handle incomplete or chunked JSON data.
    """
    def __init__(self):
        self.stream = ""

    def reset(self):
        """
        Resets the parser's internal state.
        input: None
        output: None
        """
        self.stream = ""

    def check_if_json(self):
        try:
            json.loads(self.stream)
        except ValueError:
            return False
        return True

    def consume(self, buffer: str):
        """
        Input a chunk of JSON data into the parser.
        input: buffer (str): A string containing a chunk of JSON data.
        output: None
        """
        self.stream += buffer

    def get(self):
        """
        Returns a JSON containing the partial response we have received so far by removing any incomplete keys of the objects.
        If the stream is empty, returns an empty JSON.
        input: None
        output: dict
        """
        # Case 1: stream hasn't started
        if self.stream == "":
            return {}

        # Case 2: stream is complete
        if self.check_if_json():
            return json.loads(self.stream)

        # Case 3: Stream is in process.
        # We complete unclosed strings, remove any incomplete keys in our json and close the brackets in order to have a partial result.
        inter = self.complete_unclosed_string(self.stream)
        inter = self.trim_unwanted_keys(inter)
        inter = self.remove_trailing_comma(inter)
        completed_json = self.complete_unclosed_json(inter)
        return json.loads(completed_json)

    def complete_unclosed_string(self, unclosed_string):
        number_string = unclosed_string.count('"')
        if number_string % 2 == 0:
            return unclosed_string
        return unclosed_string + '"'

    def complete_unclosed_json(self, unclosed_json):
        """
        We add any number of closing curly brackets in order to get a valid json answer
        input : unclosed_json (str)
        output : str
        """
        # We must get the number of brackets to close.
        # Brackets in a string don't count. Example : {"foo" : "bar}" needs one closing bracket.
        number_left = 0
        number_right = 0
        inside_string = False
        for char in unclosed_json:
            if char == '"':
                inside_string = not inside_string
            elif not inside_string:
                if char == '{':
                    number_left += 1
                elif char == '}':
                    number_right += 1

        return unclosed_json + "}" * (number_left - number_right)

    def remove_trailing_comma(self, stream_to_format):
        """
        We remove any trailing commas that could cause an error.
        input : stream_to_format (str)
        output : str
        """
        if stream_to_format.rstrip().endswith(','):
            return stream_to_format[:stream_to_format.rfind(",")]
        return stream_to_format

    def trim_unwanted_keys(self, stream_to_format):
        """
        A function to remove the incomplete keys in our stream value
        input: stream_to_format (str)
        output: str
        """
        # We move backward from the last character.
        # Once we find one of the meaningful punctuations ('"', '{', ',', ':') we act accordingly
        j = len(stream_to_format)
        num_quotes = 0
        while j > 0:
            match stream_to_format[j-1]:
                case '"':
                    num_quotes+=1
                case '{':
                    # We reach the beginning of an object
                    if num_quotes == 0:
                        return stream_to_format
                    if num_quotes == 2:
                        return stream_to_format[:j]
                case ':':
                    # We reach the end of a key
                    if num_quotes == 2:
                        return stream_to_format
                case ",":
                    if num_quotes == 2:
                        return stream_to_format[:j-1]
            j-=1

    def find_all_character_position(self, char, main_string):
        """
        Finds all the position of all the occurences of a character
        input:
            char (str)
            main_string (str)
        output list[int]
        """
        positions = [i for i, c in enumerate(main_string) if c == char]
        return positions
