from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from assignments.ui import render

number=int(st.query_params.get('assignment','1'))
render(number)
