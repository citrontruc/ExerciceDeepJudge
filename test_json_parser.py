"""
Test cases for the StreamingJsonParser class.
"""

from lion_clement_take_home_exercise import StreamingJsonParser

def test_start_streaming_json_parser():
    parser = StreamingJsonParser()
    parser.consume('{"')
    assert parser.get() == {}

def test_start_streaming_json_parser_2():
    parser = StreamingJsonParser()
    parser.consume('{')
    assert parser.get() == {}

def test_streaming_json_parser():
    parser = StreamingJsonParser()
    parser.consume('{"foo": "bar"}')
    assert parser.get() == {"foo": "bar"}

def test_streaming_json_parser_complete():
    parser = StreamingJsonParser()
    parser.consume('{"foo": "bar", "capri": "sun"}')
    assert parser.get() == {"foo": "bar", "capri": "sun"}

def test_chunked_streaming_json_parser():
    parser = StreamingJsonParser()
    parser.consume('{"foo":')
    parser.consume('"bar')
    assert parser.get() == {"foo": "bar"}

def test_chunked_streaming_json_parser_with_comma():
    parser = StreamingJsonParser()
    parser.consume('{"foo":')
    parser.consume('"bar", ')
    assert parser.get() == {"foo": "bar"}

def test_chunked_streaming_json_parser_2():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar')
    assert parser.get() == {"foo": "bar"}

def test_chunked_streaming_json_parser_long():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar')
    parser.consume('", "jean')
    parser.consume('": ')
    assert parser.get() == {"foo": "bar"}

def test_chunked_streaming_json_parser_longer():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar')
    parser.consume('", "jean')
    parser.consume('": ')
    parser.consume('"Claude"}')
    assert parser.get() == {"foo": "bar", "jean": "Claude"}

def test_incomplete_streaming_json_parser():
    parser = StreamingJsonParser()
    parser.consume('{"foo": "bar", "baz": "')
    assert parser.get() == {"foo": "bar", "baz" : ""}

def test_partial_streaming_json_parser():
    parser = StreamingJsonParser()
    parser.consume('{"foo": "ba')
    assert parser.get() == {"foo": "ba"}

def test_nested_objects():
    parser = StreamingJsonParser()
    parser.consume('''{
  "person": {
    "firstName": "Bob",''')
    parser.consume('''"lastName": "Smith"
  },
  "addr,''')
    parser.consume('''ess": {
    "street": "123 Main St",
    "zipCode": "90210"
  }''')
    parser.consume("}")
    assert parser.get() == {
        "person": {
            "firstName": "Bob",
            "lastName": "Smith"
        },
        "addr,ess": {
            "street": "123 Main St",
            "zipCode": "90210"
        }
        }

def test_weird_value():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar,')
    assert parser.get() == {"foo": "bar,"}

def test_weird_value():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar,",')
    parser.consume('"bar,":"' )
    assert parser.get() == {"foo": "bar,", "bar," : ""}

def test_weird_value_2():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar:')
    assert parser.get() == {"foo": "bar:"}

def test_weird_value_6():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar:ra')
    assert parser.get() == {"foo": "bar:ra"}

def test_weird_value_3():
    parser = StreamingJsonParser()
    parser.consume('{"foo"')
    parser.consume(': "bar}')
    assert parser.get() == {"foo": "bar}"}

def test_empty_objects():
    parser = StreamingJsonParser()
    parser.consume(''' {
        "settings"
                   ''')
    parser.consume('''
        : {},
        "userData": 
                   ''')
    parser.consume(''' {
            "profile": {}
        },
        "message": "Initialization complete"
        }
                   ''')
    assert parser.get() == {
        "settings": {},
        "userData": {
            "profile": {}
        },
        "message": "Initialization complete"
        }

def test_incomplete_nexted_json():
    parser = StreamingJsonParser()
    parser.consume(''' {
        "settings"
                   ''')
    parser.consume('''
        : {},
        "userData": 
                   ''')
    assert parser.get() == {
        "settings": {},
        "userData": ""
        }
    
def test_incomplete_nexted_json():
    parser = StreamingJsonParser()
    parser.consume(''' {
        "settings"
                   ''')
    parser.consume(''': {},
        "userData": {
                   "profil
                   ''')
    assert parser.get() == {
        "settings": {},
        "userData": {}
        }

    
def test_incomplete_nexted_json_2():
    parser = StreamingJsonParser()
    parser.consume(''' {
        "settings"
                   ''')
    parser.consume(''': {"test" : {"test" : {}
                   ''')
    assert parser.get() == {
        "settings": {"test" : {"test" : {}}}
        }
