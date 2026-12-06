<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Nehul Bhatnagar, ML Engineer II at Revionics in Bengaluru: LLM systems that hold up in production. A vector-search figure shows a query point whose six nearest neighbours are retrieval, multi-agent systems, evals, embeddings, data pipelines and pricing.">
</picture>

I build LLM systems that have to hold up in production: retrieval, multi-agent workflows, and the data pipelines underneath them. At Revionics, a Goldman Sachs portfolio company in Bengaluru, I own five ML, LLM and agentic pricing systems end to end, from design to production support.

**[Portfolio](https://nehul.pages.dev)** · [Résumé](https://nehul.pages.dev/resume/Nehul_Resume.pdf) · [LinkedIn](https://linkedin.com/in/nehulbhatnagar) · [Email](mailto:nbhatnagar3010@gmail.com) · [Paper](https://arxiv.org/abs/2602.07248)

**Now:** GroupBasket is in early access at [groupbasket.in](https://groupbasket.in).

&nbsp;

### Selected work

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/impact-dark.svg">
  <img src="assets/impact-light.svg" width="100%" alt="Selected work. Docs that answer back: a client-facing RAG assistant cut how-to support tickets by 70 percent. Which products belong together: a product relationship engine built on a Siamese network, FAISS and Leiden clustering helped secure 1.3 million dollars in ARR across three clients. What the orchestrator saved: an agent orchestrator cut AI-tool spend by 75 percent, about 90 thousand dollars a year projected. Trades and tweets: a Kafka trade-data job became 7 times faster, from 14 hours to under 2.">
</picture>

&nbsp;

### Experience

**Revionics** · ML Engineer II · Nov 2023 to now
- Led technical design of a multi-agent LLM pricing platform and built its workflow engine, guardrails and eval harness as FastAPI services.
- Built an async Agent-to-Agent (A2A) service on FastAPI and Google ADK that serves a multi-agent retail analytics and pricing assistant to external AI agents, with task timeouts, cancellation propagation, and idempotent, retry-safe per-agent token metering for usage-based billing.
- Shipped a client-facing RAG assistant over product help docs. How-to support tickets fell 70%.
- Built a product relationship engine (NLP + numeric Siamese network, FAISS, Leiden clustering) that cut manual product grouping by 80%+ and helped secure $1.3M ARR across three clients.
- Proposed and built an agent orchestrator that cut AI-tool spend by 75%, about $90K a year projected.
- Wrote a VAT-compliant tax calculation library that opened up $2M+ in new European revenue, and a high-performance pricing job that cut wall time by 80%+ and saves $100K+ a year in compute.

**Coinbase** · ML Engineering Intern · 2023
- Near-real-time social intelligence pipeline that pulls crypto market signals out of social media: 15K+ tweets an hour through fault-tolerant Airflow pipelines, with BERTopic and LLM embeddings for narrative detection.

**Goldman Sachs** · Summer Analyst · 2022
- Rewrote a Kafka trade-data job around multiprocessing: 6M+ messages (60 GB+) a run, 14 hours down to under 2. Unified six regression environments into one pipeline that six international engineering teams adopted.

&nbsp;

### Built after hours

<p><a href="https://groupbasket.in"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-groupbasket-dark.svg"><img src="assets/card-groupbasket-light.svg" width="49%" alt="GroupBasket, in early access: one grocery order for the whole flat. Collects requests on WhatsApp, compares Instamart and Zepto carts with fees, and posts the split to Splitwise. groupbasket.in"></picture></a> <a href="https://github.com/zerodoxxx/focusnotes"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-focusnotes-dark.svg"><img src="assets/card-focusnotes-light.svg" width="49%" alt="focusnotes, open source: take notes without breaking focus. Captures selected text, a screen area or a quick note into plain Markdown, with on-device OCR and search. Swift and C#, for macOS and Windows"></picture></a></p>

<p><a href="https://github.com/zerodoxxx/ai-usage-dashboard"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-dashboard-dark.svg"><img src="assets/card-dashboard-light.svg" width="49%" alt="ai-usage-dashboard, open source: where my AI coding tokens and dollars go. Reads Claude Code, Codex and Antigravity logs locally, with no provider API keys. Python"></picture></a> <picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-quorum-dark.svg"><img src="assets/card-quorum-light.svg" width="49%" alt="Quorum, private: one prompt, five models, one answer. Scores how much the models agree, flags contradictions, and writes one consolidated answer. Built for me and my friends"></picture></p>

**[my-own-claude-code](https://github.com/zerodoxxx/my-own-claude-code)**\
A coding agent built from scratch through the CodeCrafters challenge: the agent loop, tool calling, and file and shell tools.\
<sub>Python</sub>

&nbsp;

### Research

**[SocialPulse: An Open-Source Subreddit Sensemaking Toolkit](https://arxiv.org/abs/2602.07248)** · SocialLLM Workshop @ ICWSM 2026\
I built the NLP and generative-AI modules that turn raw subreddit threads into structured analytics on topics, sentiment and participation.

&nbsp;

### Toolkit

**ML & LLMs** multi-agent systems (Google ADK, A2A), RAG, evals, embeddings and vector search (FAISS, Pinecone), Siamese networks, clustering, NLP, fine-tuning\
**Languages & frameworks** Python, SQL, C#, C++, FastAPI, asyncio, REST APIs, TensorFlow, scikit-learn\
**Cloud & infra** GCP, Docker, Kubernetes (GKE), CI/CD, Prometheus, Grafana\
**Data** Airflow, Kafka, Spark, BigQuery, Databricks, Snowflake, MSSQL, MongoDB

&nbsp;

Hiring an ML engineer, or stuck on a production LLM problem? **[Tell me what you're shipping.](mailto:nbhatnagar3010@gmail.com)**

<sub>The figure up top is a still of the living embedding plot on [nehul.pages.dev](https://nehul.pages.dev).</sub>
