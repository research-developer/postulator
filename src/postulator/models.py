import json
from pathlib import Path
from fastmcp.utilities.json_schema_type import json_schema_to_type

# postulate_schema.json is located at repo root
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "postulate_schema.json"
POSTULATE_SCHEMA = json.loads(SCHEMA_PATH.read_text())

Postulation = json_schema_to_type(POSTULATE_SCHEMA, name="Postulation")
Person = json_schema_to_type(POSTULATE_SCHEMA["$defs"]["Person"], name="Person")
Annotation = json_schema_to_type(POSTULATE_SCHEMA["$defs"]["Annotation"], name="Annotation")
Reference = json_schema_to_type(POSTULATE_SCHEMA["$defs"]["Reference"], name="Reference")
Backlink = json_schema_to_type(POSTULATE_SCHEMA["$defs"]["Backlink"], name="Backlink")
Evidence = json_schema_to_type(POSTULATE_SCHEMA["$defs"]["Evidence"], name="Evidence")
