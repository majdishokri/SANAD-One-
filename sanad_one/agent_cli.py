import argparse, json
from .agent import Agent, Generation
from .scenario import build_tools

class ScriptedPlanner:
    """Test double only: no language model is executed."""
    name = 'scripted-test-double'
    def __init__(self, tool): self.tool=tool
    def generate(self, prompt, max_new_tokens):
        return Generation(json.dumps({'tool':self.tool}),0)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('question')
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--mock-tool',choices=['impact','fixed_point','optimize','sources','abstain'])
    group.add_argument('--falcon-revision',help='Exact Hugging Face model commit, after license review')
    args=p.parse_args()
    if args.mock_tool:
        planner=ScriptedPlanner(args.mock_tool)
    else:
        from .falcon import FalconPlanner
        planner=FalconPlanner(args.falcon_revision)
    print(json.dumps(Agent(planner,build_tools()).ask(args.question),indent=2))
if __name__=='__main__': main()
