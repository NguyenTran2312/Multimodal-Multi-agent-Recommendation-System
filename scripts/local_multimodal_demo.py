"""Start the existing graph/UI in free retrieval-only mode, using local cache."""
import argparse
import os
from pilot_commons import ROOT

os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

if __name__=='__main__':
    from src.ui.chatbot import create_app
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=7860)
    args=parser.parse_args()
    os.chdir(ROOT)
    create_app(retrieval_only=True).launch(server_name='127.0.0.1',server_port=args.port,share=False,inbrowser=False)
