
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
# from html_to_markdown import convert_to_markdown
from keybert import KeyBERT
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from groq import Groq


def get_resp(query,client):
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": f"Answer this `{query}` like a linkedin post AND ONLY RETURN RESPONSE AS A LINKEDIN POST",
            }
        ],
        model="llama-3.1-8b-instant",
        stream=False,
    )

    res = chat_completion.choices[0].message.content
    return res
def get_ans_linkedin(query,context,post,client):
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": f"Answer this `{query}` using these linkedin posts: \n  `{context}` , `{post}` \n ",
            }
        ],
        model="llama-3.1-8b-instant",
        stream=False,
    )

    res = chat_completion.choices[0].message.content
    return res
def compare(post,ai_n):
  documents = [
    post,
    ai_n
  ]

  # Create TF-IDF vectors
  vectorizer = TfidfVectorizer()
  tfidf_matrix = vectorizer.fit_transform(documents)

  # Calculate cosine similarity
  cosine_sim_matrix = cosine_similarity(tfidf_matrix)
  # man_hattan_mat = manhattan_distances(tfidf_matrix)
  # print(man_hattan_mat)

#   print(cosine_sim_matrix)
  return cosine_sim_matrix[0][1]
# Caching KeyBERT model initialization
@st.cache_resource
def key_model():
    with st.spinner("loading keybert model plz wait..."):
        return KeyBERT()

# Initialize session state variables
def init_session_state():
    if 'selected_phrases' not in st.session_state:
        st.session_state.selected_phrases = []
    if 'results' not in st.session_state:
        st.session_state.results = []
    if 'extras' not in st.session_state:
        st.session_state.extras = []

# Fetch posts from LinkedIn via Selenium
def get_posts(key_w):

    driver = webdriver.Chrome()
    driver.get("https://search.yahoo.com/web")
    srch = driver.find_element(By.ID, "yschsp")
    srch.send_keys(f'site:linkedin.com/posts {key_w}')
    driver.find_element(By.ID, "sbq-submit").click()
    time.sleep(1)

    links = set()
    for el in driver.find_elements(By.CLASS_NAME, "d-ib"):
        href = el.get_attribute('href')
        # print(href)
        if href and "https://www.linkedin.com/posts/" in href:
            links.add(href)

    extras = []
    # if not links:
    try:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)
        table = driver.find_element(By.TAG_NAME, "table")
        for j in table.find_elements(By.TAG_NAME, "a"):
            span = j.find_element(By.TAG_NAME, "span")
            extras.append(span.get_attribute('title'))
    except:
        pass
    pages = driver.find_element(By.CLASS_NAME,"pages").find_elements(By.TAG_NAME,"a")
    for page in pages:
        # print(page.get_attribute('href'))
        driver.get(page.get_attribute('href'))
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)
        # time.sleep(1)
        for el in driver.find_elements(By.CLASS_NAME, "d-ib"):
            href = el.get_attribute('href')
            # print(href)
            if href and "https://www.linkedin.com/posts/" in href:
                links.add(href)
        driver.back()        

    print(len(links))
    data = []
    # print(links)
    for link in links:
        try:
            driver.get(link)
            time.sleep(2)
            profile = []
            # getting profile data

            # for cls in ("modal__dismiss", "cta-modal","contextual-sign-in-modal__modal-dismiss"):
            try:
                driver.find_element(By.CSS_SELECTOR, ".modal__dismiss").click()
                time.sleep(1)
            except:
                pass
            profile_img = driver.find_element(By.CLASS_NAME,"base-main-feed-card__entity-lockup").screenshot_as_base64
            profile_name = driver.find_element(By.CLASS_NAME,"base-main-feed-card__entity-lockup").text
            followers = driver.find_element(By.CLASS_NAME,"public-post-author-card__followers").text
            profile.append([profile_name,profile_img])    
            # quit()
            article = driver.find_element(By.TAG_NAME, "article")
            # time.sleep(100)
            likes = ""
            comments = ""
            eng = article.find_element(By.CLASS_NAME,"main-feed-activity-card__social-actions").find_elements(by=By.TAG_NAME,value="a")
                # print(e.get_attribute('outerHTML'))
            # print(eng)  
            try:  
                likes = int(eng[0].text.replace(",","").strip())
            except:
                likes = 0
            try:        
                comments = int(eng[1].text.replace(",","").strip())
                # print([d.text for d in eng])
            except:
                comments = 0    
            followers = followers.replace("followers","").strip()
            followers = int(followers.replace(",",""))
            text = article.text
            if 'Share' in text:
                text = text[:text.find('Share')]

            data.append((link, text, profile,likes,comments,followers))
        except:
            pass    

    driver.quit()
    return data, extras


def main():
    st.title("LINKEDIN-GPT")
    init_session_state()
    with st.sidebar:
        api_key = st.text_input("Enter the Groq api key")
    client = Groq(
    api_key=api_key,
)    
    user_input = st.text_area("Enter your text below:", height=200)
    if st.button("Generate keywords") and user_input:
        post = get_resp(user_input,client)
        arr = key_model().extract_keywords(post, keyphrase_ngram_range=(3, 3), stop_words='english',
                              use_mmr=True, diversity=0.7)
        st.session_state.selected_phrases = [kw[0] for kw in arr]
        st.session_state.results = []
        st.session_state.extras = []
        # st.session_state.final = []
        st.session_state.post = post
        st.markdown(st.session_state.post)
        st.rerun()

    # Show dropdown of extracted phrases
    if "post" in st.session_state:
        with st.container(border=True):
            st.markdown(f"# Llama 3.3(groq) Response : \n {st.session_state.post}")
    if st.session_state.selected_phrases:
        choice = st.selectbox(
            "Select a phrase to fetch posts:",
            options=st.session_state.selected_phrases,
            key="phrase_select"
        )
        if st.button("Get Posts for Selection"):
            with st.spinner("Getting post from yahoo..."):
                data, extras = get_posts(choice)
                st.session_state.results = data
                st.session_state.extras = extras
                st.rerun()

    # Display fetched posts
    if "results" in st.session_state and st.session_state.results:
        with st.spinner("Comparing similarities"):
            final = []
            for link, text, profile,*eng in st.session_state.results:
                sim_score = compare(st.session_state.post,text)
                if sim_score > 0.4:
                    final.append([sim_score,eng[0],link,text,profile])
                final.sort(reverse=True)    
            # st.session_state.final[0]    
            for sim_score,likes,link,text,profile in final:    
                with st.expander(link):
                    if len(profile) > 0:
                        # st.write(len(profile[0][0].split(" ")))
                        
                        if len(profile[0][0].split(" ")) < 8:
                            width = 250
                        else:
                            width = 600    
                        # st.markdown(f"<img src=\"{profile[0][1]}\" width='100' />",unsafe_allow_html=True)
                        st.markdown(f"<img src=\"data:png;base64,{profile[0][1]}\" width='{width}' />", unsafe_allow_html=True)
                        st.markdown(f"- **{profile[0][0]}** \n")    
                    with st.container(border=True):
                        st.write(text)
                    with st.container(border=True):
                        st.markdown(f"- Similarity {sim_score}")    


        response = get_ans_linkedin(user_input,final[:1],st.session_state.post,client)
        with st.container(border=True):
            st.header("Your response: ")
            st.markdown(response)


    if st.session_state.extras:
        with st.container(border=True):
            st.subheader('More related keywords')
            for ex_opt in st.session_state.extras:
                st.markdown(f"- {ex_opt.replace("site:linkedin.com/posts","")}")
        if st.button("Add to the dropdown"):
            st.session_state.selected_phrases.extend([s.replace("site:linkedin.com/posts","") for s in st.session_state.extras])
            del st.session_state.extras

            st.rerun()


main()
