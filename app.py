import streamlit as st
from PIL import Image
import numpy as np
import json
import os
from config import OPENAI_API_KEY
from openai import OpenAI

# -----------------------------
# CONFIG
# -----------------------------

st.set_page_config(page_title="Wardrobe AI", layout="wide")

DATA_FILE = "wardrobe.json"

client = OpenAI(api_key=OPENAI_API_KEY)
# -----------------------------
# DATABASE
# -----------------------------

def load_items():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE,"r") as f:
            return json.load(f)
    return []

def save_items(items):
    with open(DATA_FILE,"w") as f:
        json.dump(items,f)

# -----------------------------
# COLOR EXTRACTION
# -----------------------------

def get_dominant_color(image):

    img = np.array(image)

    avg = img.mean(axis=(0,1))

    r,g,b = int(avg[0]),int(avg[1]),int(avg[2])

    return f"RGB({r},{g},{b})"

# -----------------------------
# AI TAG GENERATION
# -----------------------------

def generate_tags(category,color):

    prompt = f"""
    Generate 5 fashion style tags.

    Clothing Category: {category}
    Color: {color}

    Example tags: minimal, streetwear, summer, formal
    """

    try:

        res = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role":"user","content":prompt}]
        )

        return res.choices[0].message.content

    except:
        return "casual, minimal, dailywear"

# -----------------------------
# AI OUTFIT GENERATION
# -----------------------------

def fashion_chatbot(question):

    system_prompt = """
    You are an expert fashion stylist AI.

    Your knowledge includes:
    - Bollywood fashion
    - Hollywood celebrity styling
    - Korean street fashion (K-fashion)
    - European minimal fashion
    - Indian traditional wear
    - College casual outfits
    - Pinterest aesthetic outfits

    Always give structured suggestions:

    Outfit Idea
    Top
    Bottom
    Shoes
    Accessories
    Styling Tip

    Keep responses friendly and stylish.
    """

    try:

        res = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role":"system","content":system_prompt},
                {"role":"user","content":question}
            ]
        )

        return res.choices[0].message.content

    except:

        return """
✨ Outfit Idea: Cute College Look

Top: Soft pastel sweater or fitted crop top  
Bottom: High-waisted straight jeans  
Shoes: White sneakers or ankle boots  
Accessories: Small gold hoops + tote bag  

Styling Tip:
Keep makeup minimal and slightly tuck the top for a relaxed aesthetic look.
"""

# -----------------------------
# UI
# -----------------------------

st.title("👗 Wardrobe AI")
st.caption("AI powered outfit planner")

menu = st.sidebar.radio(
    "Navigation",
    ["Upload Clothes","My Wardrobe","Outfit Generator"]
)

items = load_items()


# -----------------------------
# UPLOAD
# -----------------------------

if menu == "Upload Clothes":

    st.header("Upload Clothing Item 👚")

    category = st.selectbox(
        "Select Category",
        ["Top","Bottom","Shoes","Accessories"]
    )

    uploaded_file = st.file_uploader("Upload Clothing Image")

    if uploaded_file:

        image = Image.open(uploaded_file)

        st.image(image, caption="Uploaded Item", use_column_width=True)

        color = get_dominant_color(image)

        if st.button("Add to Wardrobe"):

            file_path = os.path.join("uploads", uploaded_file.name)

            image.save(file_path)

            tags = generate_tags(category,color)

            items.append({
                "category": category,
                "color": color,
                "tags": tags,
                "image": file_path
            })

            save_items(items)

            st.success("Added to wardrobe 💖")
# -----------------------------
# WARDROBE
# -----------------------------

elif menu == "My Wardrobe":

    st.header("Your Wardrobe 👗")

    if len(items)==0:
        st.info("No clothes added yet")

    else:

        cols = st.columns(3)

        for i,item in enumerate(items):

            with cols[i%3]:

                st.image(item["image"],use_container_width=True)

                st.write(f"**{item['category']}**")

                st.caption(item["tags"])

                if st.button("Delete",key=i):

                    items.pop(i)

                    save_items(items)

                    st.rerun()
                    
#-----------------------------
#OUTFITGENERATOR--------------
#-----------------------------
elif menu == "Outfit Generator":

    st.header("✨ AI Fashion Stylist")

    question = st.text_input(
        "Ask your stylist anything",
        "How should I style a pink top for college?"
    )

    if st.button("Ask Stylist 💖"):

        reply = fashion_chatbot(question)

        st.subheader("Stylist Advice")

        st.write(reply)