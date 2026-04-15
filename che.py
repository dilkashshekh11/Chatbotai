import google.generativeai as genai

# Put your Gemini API key here
genai.configure(api_key="AIzaSyBLc7J9MBxb4LaPkhsgW779S-NnY28vS-g")

print("Available Gemini Models:\n")

for m in genai.list_models():
    print(m.name)