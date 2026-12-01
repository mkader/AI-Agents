* 4 files are a progressive tutorial, not 4 unrelated designs: each iteration addresses a limitation of the previous one.

| File	| Design	| What changes	| Main trade-off
| - | - | - | - |  
| customer_support_1.md	| One general-purpose agent with all tools	| The assistant handles the conversation and can call any search, booking, update, or cancellation tool.	| Simplest graph, but the model can take an unintended action without confirmation.
| customer_support_2.md	| Confirm every tool call	| Loads flight information into state up front and pauses before the tools node so the user can approve or deny calls.	| Strong user control, but even read-only searches require approval.
| customer_support_3.md	| Confirm only sensitive actions	| Splits read-only tools from booking, update, and cancellation tools. Only the latter require approval.	| Better conversational flow, but one assistant prompt still manages every domain.
| customer_support_4.md	| Specialist workflows	| A primary assistant hands flight, hotel, car-rental, or excursion tasks to focused assistants, each with its own tools and instructions. | Sensitive actions still pause for approval.	More focused behavior and clearer tool boundaries, at the cost of a larger, more complex graph.

* How the design evolves
  * Part 1: Give one agent broad access. It can answer questions and perform travel actions, but the example shows it can misunderstand intent and book something the user did not mean to authorize.
  * Part 2: Add a checkpoint before any tool runs. This prevents unapproved tool execution, but adds friction even for harmless lookups.
  * Part 3: Classify tools by impact. Read-only tools run without interruption; reservation changes require approval. This is a practical middle ground while keeping a single assistant.
  * Part 4: Separate responsibilities. The primary assistant delegates to domain-specific workflows. A dialog-state stack tracks which specialist is active, and each specialist has a narrower tool set and can hand control back.

* Practical takeaway
  * Use Part 1 for a simple prototype with non-consequential tools.
  * Use Part 2 when every tool action must be explicitly reviewed.
  * Use Part 3 when you want low-friction read-only interactions but approval for changes.
  * Use Part 4 when the assistant has enough distinct domains that separate prompts, tools, and workflows improve control and maintainability.
