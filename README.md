
# **LINKEDIN-GPT**

An AI-powered LinkedIn content analysis and generation tool built with **Streamlit**, **Groq's LLaMA-3 API**, **KeyBERT**, **Selenium**, and **Scikit-learn**.

The app lets you:

* Generate LinkedIn-style posts from your own ideas.
* Extract important keywords from generated content.
* Search LinkedIn posts related to those keywords (via Yahoo search + Selenium).
* Compare semantic similarity between AI-generated and existing posts.
* Draft context-aware responses using AI.

---

## **Features**

* **LinkedIn Post Generation**:
  Uses Groq's **LLaMA-3.1-8b-instant** model to generate a LinkedIn-ready post from your input.

* **Keyword Extraction**:
  Employs **KeyBERT** to find the most relevant 3-word key phrases from the generated post.

* **Web Scraping for LinkedIn Posts**:
  Uses **Selenium** to fetch related LinkedIn posts via Yahoo search.

* **Post Similarity Analysis**:
  Measures semantic similarity between AI content and scraped posts using **TF-IDF** + cosine similarity.

* **Context-Aware AI Reply**:
  Generates a response using the most similar existing LinkedIn post as reference.

* **Extra Keyword Suggestions**:
  Scrapes related keyword suggestions for deeper content exploration.

---

## **Tech Stack**

| Component               | Technology                                      |
| ----------------------- | ----------------------------------------------- |
| **Frontend/UI**         | [Streamlit](https://streamlit.io/)              |
| **AI Model**            | [Groq API](https://groq.com/) - LLaMA-3.1       |
| **Keyword Extraction**  | [KeyBERT](https://github.com/MaartenGr/KeyBERT) |
| **Web Scraping**        | [Selenium](https://www.selenium.dev/)           |
| **Similarity Analysis** | Scikit-learn (TF-IDF, cosine similarity)        |
| **Search Source**       | Yahoo Search for LinkedIn links                 |

---

## **Installation**

### **1. Clone the Repository**

```bash
git clone https://github.com/yourusername/linkedin-gpt.git
cd linkedin-gpt
```

### **2. Install Dependencies**

```bash
pip install -r requirements.txt
```


*(Make sure you have Chrome installed and the correct [ChromeDriver](https://chromedriver.chromium.org/) version in your PATH.)*

---

## **Usage**

### **1. Run the App**

```bash
streamlit run app.py
```

### **2. Steps in the App**

1. **Enter your Groq API key** in the sidebar.
2. **Type your idea** in the text area.
3. Click **Generate keywords** to:

   * Get a LinkedIn-style AI post.
   * Extract keyword phrases.
4. Select a keyword from the dropdown and click **Get Posts for Selection** to:

   * Scrape LinkedIn posts related to your keyword.
   * Compare similarity with your AI post.
5. View **AI-generated responses** based on the most relevant LinkedIn post.
6. Explore **extra keyword suggestions** and add them to the search list.

---

## **Example Workflow**

1. **Input**:

   ```
   How AI is transforming personal branding for job seekers in 2025
   ```
2. **AI Output**:

   > *(LLaMA-3 generated LinkedIn-style post)*
3. **Keywords**:

   * AI personal branding
   * job seeker transformation
   * future career strategies
4. **Scraped Posts**:

   * Links to existing LinkedIn posts with similarity scores.
5. **Final AI Reply**:

   > *(Context-aware LinkedIn response using scraped content)*

---

## **Notes & Limitations**

* LinkedIn's direct scraping is restricted — this tool uses Yahoo search as a proxy.
* Results depend on publicly available LinkedIn posts.
* Cosine similarity threshold is currently set at `0.4` for relevance filtering.
* Requires stable internet and compatible ChromeDriver.

---

## **Future Improvements**

* Direct LinkedIn API integration (if available).
* Better similarity scoring using embeddings instead of TF-IDF.
* Support for multiple AI models.
* Post scheduling & LinkedIn automation.

---

