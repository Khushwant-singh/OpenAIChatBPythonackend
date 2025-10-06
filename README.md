# OpenAIChatBPythonackend
Install dependencies
pip install -r requirements.txt -v
 
How to run
Run from command prompt - 
**.\venv\Scripts\Activate.ps1; python -m uvicorn fastapi_app:app --reload --port 8002
**

Or 
First run this
**venv\Scripts\activate
**Then start the fastapi server**
python -m uvicorn fastapi_app:app --reload --port 8002**

To cancel the exeucting application execute Ctrl-Z and then deactivate
