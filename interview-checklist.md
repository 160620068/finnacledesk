# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Mod 1:- Our application consists of a chat interface, backend server, handler and gemini api. Each component has a seperate responsibility, making application easier to understand, maintain and debug
Mod 3a:- The chat page sends request to the server, which connects to the expense claim tool through MCP. Keeping this part seperate makes the system easier to maintain and secure
Mod 3b:- The guard checks the user's request before it reaches the ai agent. The LangGraph agent then decides which tools to call and generated the final answer.
Mod 6:- I added automated evals through github actions to test the system after every push. Replay mod allows testing without the gemini calls or api calls.
2. Mod 2:- The AI uses relevant information from the finance handbook to answer questions. The found_rule_ids() function check whether the cited rules were actually retrieved from notebook. This prevent fake rule IDs like FIN-099 from appearing as source.
Mod 6:- I verfied the system using 14 eval cases, and all passed with a 0% hallucination rate on the five answer cases. These evals check correctness, security and financial decisions.
3. Mod 3a:- The agent cannot access another employee's expense claim. The tool takes no inputs and identifies the employee through request metadata.
Mod 3b:- The guard blocks requests containing another employee's ID before any ai call. The agent also has a hard limit of four AI calls per message.
Mod 4:- The Ai can read receipts but cannot make financial approval decisions. The decide_claim() python function enforces the rules, so even misleading instruction printed on receipt cannot override them
4. Mod 1:- We retry the api call a maximum of three times, with waiting period of 1 and 2 seconds. If all attempts fail, the handler displays a friendly error message instead of crashing the application
5. Mod 1:- We send the user's question to gemini and use fictional company data to protect privacy. Api keys are stored securely in the .env file and are never sent to the model
Mod 3a:- Only simulated data is used, while api keys are stored securely in .env.
6. Mod 1:- We use Chrome DB to store handbook passages as vector. Cosine similarity helps find passages that are most relevant to the employess question. This allows us to search based on meaning rather than just matching keywords.
Mod 3b:- We use LangGraph stategraph with conditional routing to manage the agent loop. It keeps track of the conversation, tool results and ai calls.
Mod 4:- I used a set of normalized(vendor, date) pairs to detect duplicate claims. Building the set takes O(n) times while each lookup takes O(1) time on average.
7. Mod 1:- The cost depends on the input and output tokens consumed. During testing, one response used 81 tokens and took 1.83 seconds. We use LangSmith to monitor actual usage and cost
Mod 3b:- An answer may require 2 or 3 ai calls when tools are involved. Token usage and response times are tracked, with cost monitored through LangSmith.
Mod 4:- In module 4 gemini reads the receipt while python makes the decision without an additional ai call. This reduces token usage, cost and response time compared to using AI for both task.
Mod 6:- All 14 evals cases cost rupees 0 in replay mode, with an estimated live paid cost of $0.0090 in total excluding embeddings. The recorded median live latency was 3.73 seconds per case calling gemini.
8. Mod 1:- I implemented the gemini integration using kiro and the provided starter code. I reviewed the requirements, verified kiro's suggestions, tested the implementation and committed the completed module using git.
Mod 2:- In Mod 2 i worked on handbook indexing, similarity search and rule id validation using kiro. I verified the requirements before implementation and checked the results through testing. Finally i committed the changes, created module 2 tag and pushed everything to github.
Mod 3a:- I implemented the expense claims tool using kiro and verified it through testing. I rejected kiro's suggestion to sort by submission date and used expense date as required
Mod 3b:- I implemented the privacy guard and LangGraph agent using kiro. I rejected kiro 3 digit only id pattern because the requirement supports 3 or 4 digits.
Mod 4:- I implemented decide_claim() to check meal limits expense deadline and duplicate claims. I followed the G.U.I.D.E workflow, rejected case only vendor normalization because extra spaces must also be ignored and passed all 43 tests.
Mod 6:- I added two eval cases for normal and positioned receipts using G.U.I.D.E workflow. I verified all 62 test cases and 14 eval cases passed along with the github actions workflow.