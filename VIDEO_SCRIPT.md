# 5-minute video script: Release Review Agent

## Before recording

- Run the app on your computer and confirm that all three releases show a saved Claude review.
- Sign in before you start recording.
- Close `.env`, `secrets.toml`, the answer keys and any window showing your email or key.
- Set browser zoom so the tables are easy to read.

## Script

### 0:00 to 0:40, the problem
**Screen:** How it works, top of the page.

> "Before an AI feature goes live, someone has to decide whether it is safe and ready. The evidence is spread across many teams and systems. A project can show GREEN while there is a serious gap underneath. I built a prototype to test whether AI can help find that gap. Everything here is synthetic, and the insurer is fictional."

### 0:40 to 1:30, how it works
**Screen:** scroll through the document table and the process diagram.

> "A release is supported by eleven documents, from a business case to a security test report. In a real organisation these would come from tools such as Jira or a model registry. Here they are example summaries.
> The application checks the facts. Claude judges whether the evidence is good enough. A named approver makes the decision. Claude cannot overrule a failed check and cannot approve anything."

### 1:30 to 2:00, three releases
**Screen:** Release list.

> "Here are three releases of an AI that suggests how to route motor claims. All three teams report GREEN. The application recommends hold for two of them and go for one."

### 2:00 to 3:30, the hidden gap
**Screen:** Release review, CT-002. Open Document 3 and point to AC6. Then open Document 5.

> "This one looks complete. Every document is there, every test says Pass, and the factual checks found nothing wrong.
> But look at the fairness requirement: compare customer groups by age band, region and preferred language. Now look at what was tested: age bands only."

**Screen:** scroll to "Why hold" and rule 7.

> "Claude found this. It names what is missing and which documents show it. A customer could be treated unfairly because of where they live or the language they speak, and nobody had checked."

### 3:30 to 4:10, the decision and the record
**Screen:** Decision. Choose Hold, type "Fairness not tested for region or preferred language." and record it. Open the Audit log.

> "The approver decides and must give a reason. The log shows who decided, what was recommended and whether they agreed. If they overrule the recommendation, that is recorded too."

### 4:10 to 4:35, the clean release
**Screen:** Release review, CT-003.

> "A reviewer that always says hold would be useless. Here the fairness test covers all three kinds of group, and the recommendation is go. A person still decides."

### 4:35 to 5:00, limits and close
**Screen:** How it works, open "Limits of this prototype".

> "This is a prototype tested on three examples that were written with AI help, so I don't claim an accuracy rate. The next steps are independent test cases and links to real systems. My takeaway: a tick is a claim, not proof. Use code for facts, AI for judgement and people for accountability."

## Tips

- Practise once with a timer. If you run long, shorten "how it works".
- Say it in your own words. The script is a guide, not something to read aloud exactly.
- If you make a mistake, pause and repeat the sentence, then cut it out afterwards.
