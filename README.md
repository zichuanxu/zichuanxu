<!-- The figures and the Writing list are redrawn daily by build.py, through .github/workflows/profile.yml. -->

<p align="center">
  <a href="https://zichuanxu.me/"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/sea-dark.svg">
    <img src="assets/sea-light.svg" width="100%" alt="Zichuan Xu. Building agents that hold up outside the demo. Below the name, a sea drawn in ASCII characters rises and falls with my contributions over the last year. A black cat in blue headphones sails across it in a paper boat, and a whale swims underneath.">
  </picture></a>
</p>

<p align="center"><samp>
  <a href="https://zichuanxu.me/">website</a> ·
  <a href="https://zichuanxu.me/blog/">blog</a> ·
  <a href="https://huggingface.co/zichuanxu">hugging face</a> ·
  <a href="https://www.linkedin.com/in/zichuanxu/">linkedin</a>
</samp></p>

I build AI agents at [Initial. S](https://initial-s.com/) in Tokyo, from the agent harness to the interface and the cloud services behind it. I'm also a Master's student at [The University of Osaka](https://www.osaka-u.ac.jp/ja), working on LLM agents and benchmarks.

### Research

<p align="center">
  <a href="https://github.com/zichuanxu/tool-bottleneck-bench"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/neck-dark.svg">
    <img src="assets/neck-light.svg" width="32%" alt="ToolBottleneckBench: characters crowd into a funnel and leave it one at a time.">
  </picture></a>
  <a href="https://github.com/zichuanxu/memshift"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/memory-dark.svg">
    <img src="assets/memory-light.svg" width="32%" alt="MemShift: a grid of 48 remembered items. After a change, some are ringed as noticed, and only some of those are then put right.">
  </picture></a>
  <a href="https://github.com/zichuanxu/closing-the-loop"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/loop-dark.svg">
    <img src="assets/loop-light.svg" width="32%" alt="Closing the loop: the words 'wait, let me check that again' go round in a ring until a blue line leads out.">
  </picture></a>
</p>

**[ToolBottleneckBench](https://github.com/zichuanxu/tool-bottleneck-bench)** keeps a tool agent's tasks fixed and changes one pressure at a time. Across 21 model and harness configurations, most failures end at a limit set by the harness. [Paper](https://arxiv.org/abs/2610.21098)

**[MemShift](https://github.com/zichuanxu/memshift)** tests a model-written memory of a person after something changes, such as the records, the definitions or the model doing the writing. Did the memory notice, and if so, is the new value right? [Paper](https://arxiv.org/abs/2611.02338)

**[Closing the loop](https://github.com/zichuanxu/closing-the-loop)** is about small reasoning models that repeat themselves until they run out of tokens. A fixed rule for editing the weights takes Qwen3.5-0.8B, in thinking mode, from 7.4% to 56.3% on MATH-500. [Post](https://zichuanxu.me/blog/closing-the-loop/) · [Model](https://huggingface.co/zichuanxu/Qwen3.5-0.8B-CLC-sel)

### Tools

**[cs-paper-figure](https://github.com/zichuanxu/cs-paper-figure-skill)** and **[cs-paper-table](https://github.com/zichuanxu/cs-paper-table-skill)** are agent skills for drawing the figures and typesetting the tables in computer-science papers.

### Writing

<!-- posts -->
- [How Lauren Tan learned to trust an overnight merge](https://zichuanxu.me/blog/learning-from-lauren-tan/) <sub>Nov 2026</sub>
- [Closing the loop: a simple rule beats an agent-written weight edit](https://zichuanxu.me/blog/closing-the-loop/) <sub>Nov 2026</sub>
<!-- /posts -->

<sub>The sea is my last year of contributions, one swell per week. [build.py](build.py) redraws it every morning.</sub>
