import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def load_workflow(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))

def test_director_workflow_is_inactive_and_graph_is_closed():
    workflow = load_workflow("workflows/cartoon_studio_director_v1.json")
    assert workflow["active"] is False
    nodes = workflow["nodes"]
    names = {node["name"] for node in nodes}
    ids = [node["id"] for node in nodes]
    assert len(ids) == len(set(ids))
    for source, ports in workflow["connections"].items():
        assert source in names
        for output in ports.get("main", []):
            for edge in output:
                assert edge["node"] in names
    assert not any(node["type"] == "n8n-nodes-base.code" for node in nodes)

def test_director_has_all_eight_stages_and_qa_gate():
    workflow = load_workflow("workflows/cartoon_studio_director_v1.json")
    names = {node["name"] for node in workflow["nodes"]}
    expected = {
        "Research Agent", "Creative Strategy Agent", "Scriptwriter Agent",
        "Character Analysis Agent", "Visual Director Agent",
        "Voice Preparation — Hassan", "Quality Assurance Gate",
        "Production Packaging", "QA Allows Review Package?",
        "Return QA Blocked", "Return Review Package",
    }
    assert expected.issubset(names)

def test_voice_subworkflow_is_inactive_and_fixed_hassan():
    workflow = load_workflow("workflows/voice/voicetut_hassan_segment_tts.json")
    assert workflow["active"] is False
    code = next(n for n in workflow["nodes"] if n["name"] == "Validate Segment + Lock Voice")["parameters"]["jsCode"]
    assert 'speaker_name:"Hassan"' in code
    assert 'voice_id:"Hassan"' in code
    assert "text.length > 950" in code
