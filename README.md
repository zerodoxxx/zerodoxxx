<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/embedding-dark.svg">
  <img src="assets/embedding-light.svg" width="100%" alt="Nehul Bhatnagar, Machine Learning Engineer II. An illustration of related product embeddings forming clusters.">
</picture>
</p>

I build and run five ML systems at **Revionics** in Bengaluru, from models that match related products to AI agents that help retailers set prices.

[Portfolio](https://nehul.pages.dev) &nbsp; / &nbsp; [LinkedIn](https://www.linkedin.com/in/nehulbhatnagar) &nbsp; / &nbsp; [Email](mailto:nbhatnagar3010@gmail.com) &nbsp; / &nbsp; [Paper](https://workshop-proceedings.icwsm.org/abstract.php?id=2026_70)

## ML in production

**Pricing agents.** I led the technical design of our multi-agent platform and built its workflow engine, guardrails and evaluation harness in FastAPI. I also wrote the metering that lets an agent retry a task without billing the customer twice.

**Product matching.** I used a Siamese network to embed product text and numeric features, FAISS to find neighbours and Leiden to cluster them. That cut manual grouping work by **over 80%**.

**Retrieval.** I built a RAG assistant that answers questions from product documentation. Customers filed **70% fewer how-to tickets**.

Previously, I built a topic detection pipeline at **Coinbase** that processed 15,000 tweets an hour. At **Goldman Sachs**, I cut a Kafka job from 14 hours to under two.

## Research and code

**[SocialPulse](https://github.com/birkelbachs/SocialPulse)**\
I wrote the NLP modules for comparing discussion topics across subreddits and co-authored the [paper for the SocialLLM workshop at ICWSM 2026](https://workshop-proceedings.icwsm.org/abstract.php?id=2026_70).

**[AI usage dashboard](https://github.com/zerodoxxx/ai-usage-dashboard)**\
I wanted to know how much of a coding session went to subagents. This reads local Claude Code, Codex and Antigravity logs and estimates the cost at API rates.

**[A coding agent in Python](https://github.com/zerodoxxx/my-own-claude-code)**\
My implementation of the CodeCrafters agent loop. The model can read and write files, run shell commands and use the results to decide what to do next.

**Quorum** (private)\
Five models answer the same question independently. Quorum flags where they disagree before synthesising a reply.

I also built [focusnotes](https://focusnotes.pages.dev) for capturing text into local Markdown files and [GroupBasket](https://groupbasket.in) for ordering groceries with flatmates on WhatsApp.
