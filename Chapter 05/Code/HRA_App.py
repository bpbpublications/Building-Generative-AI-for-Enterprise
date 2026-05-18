import torch
import bitsandbytes
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

import streamlit as st
import openai

# Set OpenAI API key

openai.api_key = YOUR_OPENAI_API_KEY


class MAConfig:
    _instance = None  # Singleton instance
    _config = {}  # Dictionary to store configurations

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MAConfig, cls).__new__(cls)

            cls._instance.setConfig()

        return cls._instance

    def setConfig(cls):
        #Set configurations from a dictionary
        cls.set("OurCompany","Visi Labs")
        cls.set("Product", "Cognivo")

    def set(cls, key, value):
        #Set a configuration value
        cls._config[key] = value

    def get(cls, key, default=None):
        #Get a configuration value, return default if not found.
        return cls._config.get(key, default)

    def getAllConfig(cls):
        #Return all configurations as a dictionary
        return cls._config.copy()

import torch
import bitsandbytes
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Load 4-bit quantized model (Q-LoRA base or fine-tuned model)
model_name = "google/flan-t5-large"
tokenizer = AutoTokenizer.from_pretrained(model_name)

model = AutoModelForSeq2SeqLM.from_pretrained(
    model_name,
    device_map="auto",
    quantization_config={
        "load_in_4bit": True,
        "bnb_4bit_quant_type": "nf4",
        "bnb_4bit_use_double_quant": True,
        "bnb_4bit_compute_dtype": torch.bfloat16
    }
)

# Function to extract skills
def HRA_Talent_Extract_Skills(text: str):
    prompt = f"Extract skills: {text}"
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, padding=True).to(model.device)

    with torch.no_grad():
        output = model.generate(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_new_tokens=64,
            do_sample=False
        )

    return tokenizer.decode(output[0], skip_special_tokens=True)



Import streamlit as st
st.set_page_config(page_title="HR Assistant", layout="wide")
st.sidebar.title("Features")
menu_main = st.sidebar.radio("Select Feature", ["Talent"])
submenu = None
if menu_main == "Talent":
    submenu = st.sidebar.radio("Select Action", ["Match Skills"])
st.title("Welcome to the Application")
if submenu:
    st.subheader(f"{submenu} Section")
    st.write(f"This is the {submenu.lower()} section.")
    if submenu == "Match Skills":
        resume_text = st.text_input("Resume")
        jd_text = st.text_input("JD")
	
        if st.button("Get Skills"):
            st.write("Extracting skills...")

            resume_skills = HRA_Talent_Extract_Skills(resume_text)
            jd_skills = HRA_Talent_Extract_Skills(jd_text)
            
            st.write("Skills mentioned in the resume")
            st.write(resume_skills)

            st.write("Skills mentioned in the JD")
            st.write(jd_skills)
