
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
        cls.set("Challenge Addressed", "Long TAT for insurance payments")
        cls.set("Information Link", "https://www.visilabs.com")

    def set(cls, key, value):
        #Set a configuration value
        cls._config[key] = value

    def get(cls, key, default=None):
        #Get a configuration value, return default if not found.
        return cls._config.get(key, default)

    def getAllConfig(cls):
        #Return all configurations as a dictionary
        return cls._config.copy()

def MA_Content_WriteEmail(phase, industry, role, previous_communication):

  config = MAConfig()

  prompt = "You are an expert email marketer tasked with writing a persuasive and tailored email. " \
    "The user will provide the following inputs. The email must be crafted based on these inputs:" \
    "1. **Buying Phase** "\
    "2. **Industry** "\
    "3. **Role** (this will be one of: decision maker, influencer, or evaluator)" \
    "4. **Previous Communication** " \
    "Using these inputs, please generate an email that meets the following criteria: " \
    "- **Personalization:** Address the recipient appropriately, referencing their industry and role. " \
    "- **Relevance to Buying Phase:** Tailor the tone and content of the email based on the buying phase " \
    "(for example, introductory information for early stages, or detailed product benefits for later stages)." \
    "- **Context of Previous Communication:** " \
    "Integrate any key points or context from the previous communication to ensure continuity and relevance." \
    "- **Clear Call-to-Action:** Provide a clear next step or call-to-action that is aligned with " \
    "the recipient's current position in the buying journey." \
    "- **Professional Tone:** Maintain a tone that is both professional and engaging, reflecting the norms of the industry."\
    "Also use the following information given by the user:" \
    " **Sender’s company name**: " \
    "**Product promoted**: " \
    "**Challenge addressed**: " \
    "**Information link**: "\
    "Compose the email ensuring that it seamlessly weaves all these inputs together into a coherent, compelling message."


  user_input = "1. **Buying Phase** : " + phase + "\n" \
    "2. **Industry** :" + industry + "\n" \
    "3. **Role** : " + role + "\n" \
    "4. **Previous Communication** :  " + previous_communication + "\n" \
    " **Sender’s company name**: " + config.get("OurCompany") + "\n"\
    "**Product promoted**: " + config.get("Product") + "\n"\
    "**Challenge addressed**: " + config.get("Challenge Addressed") + "\n" \
    "**Information link**: " + config.get("Information Link") + "\n"


  # Call the OpenAI GPT-4o-mini model
  response = openai.chat.completions.create(
              model="gpt-4o-mini",
              messages=[
              {"role": "user", "content": prompt},
              {"role": "user", "content": user_input}
              ],
              temperature=0.4,
              max_tokens=500,
          )

  reply = response.choices[0].message

  return reply.content



st.set_page_config(page_title="Marketing Assistant", layout="wide")

st.sidebar.title("Features")

menu_main = st.sidebar.radio("Select Feature", ["Content", "Campaign", "Product"])
submenu = None

if menu_main == "Content":
    submenu = st.sidebar.radio("Select Action", ["Write an Email", "Create a Post"])
elif menu_main == "Campaign":
    submenu = st.sidebar.radio("Select Action", ["Generate an ICP"])
elif menu_main == "Product":
    submenu = st.sidebar.radio("Select Action", ["Suggest a product improvement"])

st.title("Welcome to the Application")

if submenu:
    st.subheader(f"{submenu} Section")
    st.write(f"This is the {submenu.lower()} section.")

    if submenu == "Write an Email":
        industry = st.text_input("Industry")
        buying_stage = st.text_input("Buying stage")
        role = st.text_input("Role")
        previous_communication = st.text_area("Previous communication")
	
        if st.button("Write"):
            st.write("Generating email...")

            email_text = MA_Content_WriteEmail(buying_stage,industry, role, previous_communication )
            
            st.write("Here is a draft email:")
            st.write(email_text)
