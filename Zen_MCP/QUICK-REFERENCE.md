# 🎯 Zen Models Quick Reference Guide

## Task → Model Selection Matrix

### 🔧 Code Generation Tasks

| Task Type | Model | Quality | Speed | Command |
|-----------|-------|---------|-------|---------|
| **Algorithm implementations** | `qwen/qwen-2.5-coder-32b-instruct` | 10/10 | Fast | Data structures, linked lists, complex algorithms |
| **Production code with trade-offs** | `deepseek/deepseek-chat-v3.1` | 9/10 | Fast | Regex, validation, practical solutions |
| **Complex algorithms + reasoning** | `deepseek/deepseek-r1` | 10/10 | Slow | Palindromes, DP problems, edge cases |
| **Code with documentation** | `qwen/qwen3-coder` | 9/10 | Fast | Well-commented implementations |

### 🧠 Reasoning & Logic Tasks

| Task Type | Model | Quality | Speed | Command |
|-----------|-------|---------|-------|---------|
| **Formal logic & syllogisms** | `deepseek/deepseek-r1-distill-llama-70b` | 9/10 | Medium | Logic puzzles, categorical reasoning |
| **Deep reasoning** | `deepseek/deepseek-r1` | 10/10 | Slow | Mathematical proofs, complex problems |

### 🏗️ Architecture & Design Tasks

| Task Type | Model | Quality | Speed | Command |
|-----------|-------|---------|-------|---------|
| **Architecture decisions** | `qwen/qwen-2.5-72b-instruct` | 10/10 | Medium | Microservices vs monolith, trade-offs |
| **API comparisons** | `qwen/qwen3-235b-a22b` | 9/10 | Medium | REST vs GraphQL, design decisions |
| **Architecture diagram analysis** | `qwen/qwen2.5-vl-32b-instruct` | 10/10 | Medium | Visual system design review |
| **Concise API comparisons** | `nousresearch/hermes-3-llama-3.1-405b` | 9/10 | Medium | 3-point summaries |

### 📊 Analysis & Review Tasks

| Task Type | Model | Quality | Speed | Command |
|-----------|-------|---------|-------|---------|
| **Code analysis & SQL** | `meta-llama/llama-3.3-70b-instruct` | 8/10 | Medium | Code reviews, database queries |
| **Deep analysis** | Gemini Pro via `zen_clink` | 10/10 | Medium | Comprehensive comparisons with tables |

### 📚 Educational & Documentation Tasks

| Task Type | Model | Quality | Speed | Command |
|-----------|-------|---------|-------|---------|
| **Algorithm complexity** | `google/gemma-3-27b-it` | 8/10 | Fast | Time complexity, CS theory |
| **Software principles** | `mistralai/mistral-nemo` | 9/10 | Medium | SOLID, design patterns |

### 👁️ Vision & Multimodal Tasks

| Task Type | Model | Quality | Speed | Command |
|-----------|-------|---------|-------|---------|
| **IDE screenshots & visuals** | `nvidia/nemotron-nano-12b-v2-vl` | 9/10 | Medium | Code editor analysis, visual descriptions |
| **Architecture diagrams** | `qwen/qwen2.5-vl-32b-instruct` | 10/10 | Medium | System design reviews (20+ point checklists) |

---

## 🚀 Quick Command Templates

### Template 1: Auto-Select Best Model
```
Claude, check Zen-Models-Updated.csv and use the best FREE model via Zen MCP for:
[YOUR TASK HERE]
```

### Template 2: Specific Task Category
```
Based on Zen-Models-Updated.csv, delegate this [code-gen/reasoning/architecture/analysis]
task to the optimal model:
[YOUR TASK HERE]
```

### Template 3: Premium Analysis (Gemini Pro)
```
Use zen_clink with Gemini Pro (per CSV) for deep analysis:
[YOUR COMPLEX TASK HERE]
```

### Template 4: Multi-Step with Mixed Models
```
Using Zen-Models-Updated.csv, route these tasks optimally:
1. [CODE TASK] → Use code-gen model
2. [ANALYSIS TASK] → Use analysis model
3. [REASONING TASK] → Use reasoning model
```

### Template 5: Cost Optimization
```
Before using Claude tokens, check Zen-Models-Updated.csv for a free model
that can handle: [YOUR TASK]
```

---

## 📋 Decision Tree

```
START: What's your task?
│
├─ Simple code fix/refactor (< 50 lines)
│  └─ Use: deepseek/deepseek-chat-v3.1 (9/10, Fast)
│
├─ Complex algorithm implementation
│  ├─ Need deep reasoning + edge cases?
│  │  └─ Use: deepseek/deepseek-r1 (10/10, Slow)
│  └─ Need clean code + tests?
│     └─ Use: qwen/qwen-2.5-coder-32b-instruct (10/10, Fast)
│
├─ Architecture decision
│  ├─ Text-based analysis?
│  │  └─ Use: qwen/qwen-2.5-72b-instruct (10/10, Medium)
│  └─ Have a diagram?
│     └─ Use: qwen/qwen2.5-vl-32b-instruct (10/10, Medium)
│
├─ API comparison
│  ├─ Need detailed analysis?
│  │  └─ Use: qwen/qwen3-235b-a22b (9/10, Medium)
│  └─ Need 3-point summary?
│     └─ Use: nousresearch/hermes-3-llama-3.1-405b (9/10, Medium)
│
├─ Logic puzzle / reasoning
│  ├─ Formal logic?
│  │  └─ Use: deepseek/deepseek-r1-distill-llama-70b (9/10, Medium)
│  └─ Complex reasoning?
│     └─ Use: deepseek/deepseek-r1 (10/10, Slow)
│
├─ Educational explanation
│  ├─ Algorithm theory?
│  │  └─ Use: google/gemma-3-27b-it (8/10, Fast)
│  └─ Design patterns?
│     └─ Use: mistralai/mistral-nemo (9/10, Medium)
│
├─ Deep comprehensive analysis
│  └─ Use: Gemini Pro via zen_clink (10/10, Medium)
│
└─ Code review / SQL
   └─ Use: meta-llama/llama-3.3-70b-instruct (8/10, Medium)
```

---

## 🎯 Speed vs Quality Trade-offs

### When You Need Speed (Fast)
- `deepseek/deepseek-chat-v3.1` - Practical solutions (9/10)
- `qwen/qwen-2.5-coder-32b-instruct` - Clean code (10/10)
- `qwen/qwen3-coder` - Documented code (9/10)
- `google/gemma-3-27b-it` - Theory (8/10)

### When You Need Quality (10/10)
- `deepseek/deepseek-r1` - Complex algorithms (Slow)
- `qwen/qwen-2.5-72b-instruct` - Architecture (Medium)
- `qwen/qwen-2.5-coder-32b-instruct` - Clean code (Fast)
- `qwen/qwen2.5-vl-32b-instruct` - Diagrams (Medium)
- Gemini Pro via `zen_clink` - Deep analysis (Medium)

### Balanced (9/10, Medium Speed)
- `qwen/qwen3-235b-a22b` - API comparisons
- `mistralai/mistral-nemo` - Principles
- `nvidia/nemotron-nano-12b-v2-vl` - Vision
- `deepseek/deepseek-r1-distill-llama-70b` - Logic
- `nousresearch/hermes-3-llama-3.1-405b` - Concise analysis

---

## 🔴 Models to AVOID (Unavailable)

❌ `google/gemini-2.0-flash-exp` - 404 error
❌ `meta-llama/llama-3.3-8b-instruct` - 404 error
❌ `arliai/qwq-32b-arliai-rpr-v1` - Privacy config required
❌ `agentica-org/deepcoder-14b-preview` - Privacy config required

---

## 💡 Pro Tips

1. **For maximum token savings**: Always check CSV first before using Claude
2. **For vision tasks**: Use the VL models - they handle both images AND text excellently
3. **For architecture**: `qwen/qwen2.5-vl-32b-instruct` gives 20+ point checklists!
4. **For speed**: Fast models are 9/10 quality - use them for most tasks
5. **For premium without Claude tokens**: Use `zen_clink` with Gemini Pro

---

## 📞 Usage Examples

### Example 1: Code Generation
```
"Using Zen-Models-Updated.csv, generate a binary search tree implementation"
→ Routes to: qwen/qwen-2.5-coder-32b-instruct (10/10, Fast)
```

### Example 2: Architecture Review
```
"Check CSV and analyze my microservices architecture diagram"
→ Routes to: qwen/qwen2.5-vl-32b-instruct (10/10, Medium)
```

### Example 3: Quick Refactor
```
"CSV lookup: refactor this 20-line function to be more readable"
→ Routes to: deepseek/deepseek-chat-v3.1 (9/10, Fast)
```

### Example 4: Educational
```
"Per CSV, explain Big-O notation with examples"
→ Routes to: google/gemma-3-27b-it (8/10, Fast)
```

### Example 5: Premium Analysis
```
"Use zen_clink Gemini Pro (CSV recommended) for comprehensive REST vs GraphQL analysis"
→ Routes to: Gemini Pro via clink (10/10, Medium)
```

---

## 📊 Summary Statistics

- **Total Models Tested**: 14 working models
- **10/10 Quality Models**: 5 models
- **9/10 Quality Models**: 7 models
- **8/10 Quality Models**: 2 models
- **Fast Speed**: 5 models
- **Medium Speed**: 8 models
- **Slow Speed**: 1 model (but 10/10 quality)
- **Vision Capable**: 2 models
- **Premium Option**: Gemini Pro via zen_clink

**Average Quality Score**: 9.2/10 across all tested models

---

*Last Updated: Generated from comprehensive testing session*
*CSV File: Zen-Models-Updated.csv*
