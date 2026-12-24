# STRATEGY MEMO: GlobalTech Retail Multi-Lingual Chatbot Upgrade

**To:** GlobalTech Retail Leadership Team  
**From:** Mohamed Salah, Junior AI Consultant, NexusGen AI  
**CC:** Marcus Chen, Senior AI Solutions Architect  
**Date:** December 24, 2026  
**Subject:** Transition Strategy for Generative AI Customer Support  

---

We recommend moving your customer service to a generative AI model, in controlled stages, with your current system kept as a fallback until the new one has earned your confidence. This memo explains why, how we will limit the risks, and how you will be able to judge the results.

## Section 1: Architecture: Why Generative AI

**The difference.** Your current system is rule-based and behaves like a **discriminative** system: it sorts each message into a predefined category and returns the answer attached to that category. (Strictly, a discriminative model *learns* the boundaries between categories from data, while hand-written rules are coded by people; both choose from a fixed set.) A **generative** model learns the patterns of language itself and composes a new response to each message.

| | Current approach | Generative approach |
|---|---|---|
| What it does | Selects a prepared answer | Writes an answer for the message received |
| Unexpected phrasing | Often fails or misroutes | Usually understood |
| New language | New rules and scripts to write | Supported by the same model, then tested |
| Predictability | High | Lower, so safeguards are needed |

**Why it is needed for multi-lingual support.** Customers describe the same problem in countless ways, with typos, mixed languages and several questions at once. A rule-based system needs those variations anticipated separately in every language, so cost and maintenance grow with each market. A generative model can understand and reply across many languages from a single system, which makes expansion a matter of testing and approval rather than rebuilding.

**The trade-off.** You give up some predictability in exchange for coverage. Quality also varies between languages, so we will approve each language individually. Fixed, rule-based handling should remain for high-stakes actions such as payments, identity checks and account deletion.

## Section 2: Prompting Strategy: Negative Prompting and Risk Mitigation

**Negative prompting** means telling the model explicitly what it must not do, in addition to what it should do. Our prototype instructs the assistant, among other things, not to:

- use slang or profanity, or mirror a customer's hostility;
- give legal advice, admit liability, or promise refunds or compensation;
- invent policies, prices or order details;
- request passwords or payment card numbers.

**What it can and cannot do.** Negative prompting substantially shapes the model's behavior, but it **cannot guarantee** it. A model can still make mistakes, and a determined user may try to talk it out of its instructions. We therefore would not rely on any single control:

| Risk | Safeguards |
|---|---|
| Offensive or unprofessional language | Negative prompt; provider safety filters; output screening |
| Invented information (hallucination) | Answer only from your approved knowledge base; hand over when the answer is not there |
| Legal or financial commitments | Negative prompt; automatic escalation of legal and compensation topics |
| Manipulation by users | Separate customer text from instructions; adversarial testing before launch |
| Personal data exposure | Collect only what is needed; review data handling terms and applicable privacy law before using real data |
| Service outage or poor performance | Fallback to the current system and human agents |

The prototype demonstrates the negative prompt, safety filters, separation of customer text and error handling. The other safeguards are proposed for the pilot.

**Staged rollout.** (1) Offline testing on historical data. (2) Shadow mode: the model drafts replies that customers do not see. (3) Agent-assist: your staff approve drafts. (4) A limited live pilot with an immediate off switch. You decide whether to move to each next stage.

## Section 3: Evaluation Plan: BLEU and Human-in-the-Loop

### Translation: BLEU score

**BLEU** (Bilingual Evaluation Understudy) measures how closely a machine translation matches a trusted human translation by counting shared words and short word sequences (up to four words), with a penalty for output that is too short. It runs from 0 to 100; higher means closer to the reference.

**Method.** For each language, we will compare the model's translations with human reference translations from your historical data, using the same test set and settings for every model and prompt version.

**Baseline on your sample.** We scored the 20 English-to-French examples provided (sacreBLEU 2.6.0, default settings): **corpus BLEU = 26.1**. These are the machine translations supplied in the file, not output from our prototype.

That figure should not be read as "26% correct":

| Example | Sentence BLEU | What a reviewer sees |
|---|---|---|
| #4, forgotten password | 62.7 | Acceptable; close to the reference wording |
| #11, request for a human agent | 5.6 | Meaning largely preserved, but worded differently |
| #6, gift card at checkout | 4.5 | Real error: the idea of a card *balance* is lost |

BLEU gives #11 and #6 similarly low scores although only #6 loses important information. We will therefore use BLEU to **compare versions and detect regressions**, and have fluent speakers review low-scoring and sensitive sentences (payments, warranties, data deletion). A sample of 20 is too small to set a launch threshold; we propose at least several hundred sentences per language.

### Open-ended chat: why BLEU is not suitable

A conversation has many good answers. A reply can be helpful and safe while sharing few words with a sample answer, and score poorly. A reply can also share most of the words and be dangerously wrong: one missing "not" reverses a refund policy but barely changes the score. BLEU measures wording overlap, not accuracy, helpfulness, tone or safety.

### Human-in-the-loop and A/B testing

**Human-in-the-loop (before and during launch).** Trained reviewers, including native speakers, score replies from 1 to 5 on accuracy, helpfulness, tone and language quality, and record any policy violation as pass or fail. Every escalated or low-rated conversation is reviewed, along with a random sample of the rest. Findings feed back into the prompt and knowledge base, and each change is retested.

**A/B testing (limited live pilot).** A small random share of customers uses the new assistant while the rest use the current system. We compare:

- issue resolution rate and repeat contacts;
- customer satisfaction;
- escalation rate to human agents;
- policy violations.

**Proposed conditions for expansion**, to be agreed with you in advance: no critical safety or legal violations in the review sample, and resolution and satisfaction at least equal to the current system.


