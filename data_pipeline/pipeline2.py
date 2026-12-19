# pipeline.py
from extract import extract
from transform import transform
from validate import validate
from load2 import load
 
def run_pipeline():
    raw = extract()
    loadd = load(raw)
    transformed = transform(loadd)
    validate(transformed)
if __name__ == "__main__":
    run_pipeline()
 