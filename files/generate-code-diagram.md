Role: You are an expert software architect. I need a "bird's-eye view" dependency diagram of my codebase to understand how files, functions, and variables interact.
Task: Analyze the provided code files and generate a Mermaid.js flowchart (graph TD or graph LR) that maps out the project structure and dependencies.
Requirements for the Diagram:
File Nodes (Subgraphs): Create a subgraph for each file (e.g., subgraph File_Name.js).
Contents: Inside each file's subgraph, list the primary exported/global Variables and Functions as individual nodes. Do not include internal local variables.
Relationships (Arrows): Draw directed arrows to show dependencies. If File B uses a function or variable from File A, draw an arrow from the dependent node to the source node (e.g., FileB_Func --> FileA_Var). Label the arrows with the action (e.g., |uses|, |imports|, |calls|).
Output Format:
Please output only the Mermaid.js code block, starting with ```mermaid.
Here are the code files:
