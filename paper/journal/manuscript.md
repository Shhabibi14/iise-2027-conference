---
title: "When does dependency-aware validation pay off? A cost–risk–recovery framework for reusing manufacturing knowledge after system change"
---

<!--
Journal manuscript (anonymized). Primary target: Computers & Industrial Engineering
(Elsevier). Alternate: International Journal of Production Research (Taylor & Francis).
Reference style: APA 7 author–date (required by IJPR; accepted by C&IE at first
submission). Every [[TO COMPLETE ...]] marker must be resolved before submission;
see submission-checklist.md.
-->

**Running title:** Dependency-aware validation of manufacturing knowledge

## Abstract

Reusing explicit manufacturing knowledge after equipment replacement, relocation or other system change is a decision under uncertainty. Reusing an invalid proposition causes costly errors, while revalidating everything delays ramp-up. We formulate item-level knowledge validation as a sequential cost–risk–recovery problem in which a planner selects validation actions, decides when to stop, and then either reuses each proposition or refers it to engineers. The approach combines a contextual dependency graph, a context-weighted latent-pattern validity model learned from historical changes, item-specific shift warnings and a two-step lookahead planner; an exact linear program serves as a benchmark for small instances. We evaluate it on a controlled probability study, a five-station stochastic line, two five-axis CNC datasets and the Intel MiniFab benchmark, using a matched factorial ablation. On the line, learned policies roughly halve cost relative to a fixed-dependency graph (32.42 to 16.67) and raise correct reuse from 4.52 to 14.98 items. However, cross-item dependency modelling and lookahead add little over a matched independent planner, and no learned policy meets the risk and recovery targets on MiniFab. Item-specific shift warnings show the clearest benefit. The results identify when dependency-aware validation pays off and when calibrated independence suffices.

**Keywords:** manufacturing knowledge transfer; reconfigurable manufacturing; sequential decision-making; Bayesian inference; distribution shift; production ramp-up

## 1. Introduction

Production systems change continually through technology upgrades, new products, capacity expansion and relocation. Reconfigurable manufacturing systems are designed to absorb such changes in hardware and control (Koren et al., 1999; Koren et al., 2018). A change, however, alters not only physical assets but also the validity of the operational knowledge on which engineers rely. A changeover time established on one machine, a scrap-rate limit associated with one supplier, or a bottleneck identified under one demand mix may no longer describe the target system. Other statements, such as a flow-conservation identity, remain valid regardless of the change. Treating all statements alike discards this distinction.

Two industrial responses mark the extremes. The first revalidates everything: Intel's *Copy EXACTLY!* strategy, for example, avoids selective reuse by replicating and requalifying the source process in full (McDonald, 1997; Terwiesch & Xu, 2004). This minimizes the risk of acting on false beliefs but consumes engineering time during ramp-up, when time is most valuable (Terwiesch & Bohn, 2001; Glock & Grosse, 2015). The second reuses knowledge as-is, which is cheap when the knowledge still holds and costly when it does not. Research on knowledge transfer explains why neither extreme is satisfactory. Production know-how is "sticky" and bound to its context (von Hippel, 1994; Szulanski, 1996), and the amount of knowledge worth transferring has an economic optimum (Lang et al., 2014).

This paper studies the intermediate decision at the granularity of individual, testable propositions. After a known contextual change, we ask three questions: which propositions can be reused, which should be checked, and which check deserves the next unit of engineering effort? The problem is sequential. A short trial may change confidence in the tested proposition and, through shared contextual dependencies, in untested ones. The resulting evidence may justify stopping, acquiring another observation, or referring the item to engineers. The central difficulty is to exploit such dependencies without propagating unreliable historical information when the target system differs from anything seen before.

We do not detect faults, learn a new process model, or replace engineering judgment. We support an auditable decision about which propositions to reuse, validate or refer.

### 1.1 Research questions

The study addresses four research questions (RQs):

- **RQ1.** When does modelling dependencies between knowledge items reduce validation cost, and when does a misspecified dependency structure harm it?
- **RQ2.** Under distribution shift, do item-specific (local) shift warnings outperform a single global warning and unguarded adaptation?
- **RQ3.** In an integrated sequential planner evaluated on simulated and real manufacturing data, which component (cross-item dependency modelling, local warnings or lookahead) contributes to performance?
- **RQ4.** Can a policy selected on calibration data meet prespecified risk and recovery targets on held-out data?

### 1.2 Contributions

The paper makes four contributions:

1. **Formulation.** Item-level knowledge validation after system change is formulated as a sequential cost–risk–recovery problem. The formulation separates incorrect reuse, correct reuse and lost valid knowledge, and allows risk and recovery targets to be declared infeasible rather than silently relaxed.
2. **Method.** A context-weighted latent-pattern validity model learned from historical changes is combined with persistent item-specific shift warnings, a conservative screening rule and a two-step lookahead planner over heterogeneous evidence. An exact occupancy-measure linear program serves as a benchmark for small finite instances.
3. **Evaluation design.** A matched factorial ablation isolates the effects of the prior model, the warning type and lookahead. It spans a controlled probability study, a stochastic five-station line, two public five-axis CNC datasets and the Intel MiniFab benchmark.
4. **Evidence on when structure helps.** Fixed dependency structures help only when the assumed dependencies hold. Local shift warnings show the clearest benefit, while cross-item modelling and lookahead add little over a calibrated independent planner on the data available. These findings tell practitioners which complexity is worth adopting.

Section 2 reviews related work. Section 3 defines the problem and Section 4 the method. Section 5 describes the experimental design and Section 6 reports results. Section 7 discusses implications and limitations, and Section 8 concludes.

## 2. Literature review

### 2.1 Ramp-up, reconfiguration and manufacturing knowledge transfer

Reconfigurable manufacturing systems are designed for rapid adjustment of capacity and functionality (Koren et al., 1999; Koren & Shpitalni, 2010; Koren et al., 2018). Ramp-up research models the trade-off between producing and learning after a change (Terwiesch & Bohn, 2001) and the conditions under which a copy-exactly strategy is preferable to process adaptation (Terwiesch & Xu, 2004). Reviews of ramp-up decision support find that most models act at the level of the line, product or capacity, not at the level of individual knowledge items (Surbier et al., 2014; Glock & Grosse, 2015). Doltsinis et al. (2014) applied Markov decision models to station ramp-up, again at the level of the physical system.

Organizational research shows that production knowledge depreciates and transfers imperfectly across sites (Argote et al., 1990; Argote & Ingram, 2000). Its transfer is impeded by stickiness and context dependence (von Hippel, 1994; Szulanski, 1996; Tyre & von Hippel, 1997). Production know-how keeps changing after transfer (Ferdows, 2006). Relocation studies document the loss of embedded shop-floor knowledge (Præst Knudsen & Madsen, 2014), and Lang et al. (2014) show that the economic value of transfer depends on complexity. These studies motivate selective transfer but do not provide a decision procedure for which individual statements to reuse.

### 2.2 Structured representations of manufacturing knowledge

Knowledge graphs and ontologies represent assets, processes and their relations (Hogan et al., 2022). In manufacturing, they support resource allocation, maintenance recommendation and cognitive production control (Buchgeher et al., 2021; Wan et al., 2024; Sapel et al., 2025). These representations are usually large and descriptive. We instead use a deliberately lightweight bipartite graph linking contextual factors to propositions. Its purpose is to localize possible invalidation, not to encode a factory ontology. Bayesian networks are well established for reliability and fault diagnosis (Langseth & Portinale, 2007; Cai et al., 2017), and decision-theoretic troubleshooting selects observations by expected cost (Heckerman et al., 1995). These methods diagnose a fault in a fixed system. Our problem is different: deciding whether previously valid statements still hold in a changed one.

### 2.3 Learning under distribution shift

Transfer learning and domain adaptation address changes in data distributions and tasks (Pan & Yang, 2010; Quiñonero-Candela et al., 2009). Related problems include covariate shift (Shimodaira, 2000), concept drift (Gama et al., 2014; Lu et al., 2019) and negative transfer, where source information harms the target (Zhang et al., 2023). In manufacturing, transfer learning has been used mainly to adapt predictive models such as quality predictors (Tercan & Meisen, 2022). Causal transportability theory specifies when relations established in one population hold in another (Pearl & Bareinboim, 2014). Our decision variable differs: we decide whether to reuse an existing proposition, not how to retrain a model. A transferred predictive model can itself be treated as a proposition about calibrated performance, so the two approaches are complementary.

### 2.4 Sequential information acquisition

Value-of-information theory selects observations by their decision consequences (Howard, 1966). Bayesian experimental design (Chaloner & Verdinelli, 1995; Rainforth et al., 2024) and optimal learning (Frazier et al., 2008; Powell & Ryzhov, 2012) provide sequential policies, including knowledge-gradient policies for correlated beliefs (Frazier et al., 2009). Krause and Guestrin (2009) study optimal observation selection in graphical models. When the state of interest is latent and evidence arrives sequentially, a partially observable Markov decision process (POMDP) is a natural representation (Kaelbling et al., 1998). POMDPs are widely used for inspection planning (Papakonstantinou & Shinozuka, 2014; Memarzadeh & Pozzi, 2016). Constrained MDPs admit occupancy-measure linear programs (Altman, 1999). Robust MDPs handle uncertain transition models (Iyengar, 2005; Nilim & El Ghaoui, 2005; Wiesemann et al., 2013). Most of these formulations assume continuous beliefs, homogeneous sensors or a single asset. They do not address binary validity of many interdependent propositions under evidence of differing cost and quality.

### 2.5 Risk control and selective decisions

The reuse-or-refer decision is a selective decision with a reject option (Chow, 1970). Distribution-free risk control offers finite-sample guarantees on such decisions under exchangeability (Bates et al., 2021; Angelopoulos et al., 2025). These guarantees are attractive for safety-relevant reuse. However, they require exchangeable calibration data, which is what a system change typically breaks. We therefore use posterior risk limits with a conservative screen, state explicitly that they are not distribution-free guarantees, and identify distribution-free calibration as future work.

### 2.6 Research gap

Table 1 summarizes the gap. No stream combines item-level validity, context-specific dependency, heterogeneous evidence, sequential stopping and explicit risk–recovery trade-offs. The component methods (Bayesian updating, lookahead search, linear programming) are established. The contribution lies in the problem formulation, its integration for manufacturing knowledge reuse, and the evidence on which components matter.

: Table 1. Coverage of the decision elements by related research streams (✓ addressed; ◐ partly; – not addressed).

| Research stream | Item-level validity | Context-specific dependency | Heterogeneous evidence | Sequential stopping | Risk–recovery trade-off |
|---|---|---|---|---|---|
| Ramp-up and copy-exactly models | – | – | – | ◐ | ◐ |
| Manufacturing knowledge graphs | ◐ | ◐ | – | – | – |
| Transfer learning / domain adaptation | – | ◐ | – | – | – |
| Value of information / optimal learning | – | ◐ | ◐ | ✓ | – |
| Inspection POMDPs | – | – | ◐ | ✓ | ◐ |
| Distribution-free risk control | – | – | – | – | ✓ |
| **This paper** | ✓ | ✓ | ✓ | ✓ | ✓ |

## 3. Problem formulation

### 3.1 Knowledge items, context and validity

Table 2 lists the notation. The source system has context $\mathbf{x}^0$ and the target system has context $\mathbf{x}$. Contexts are described by $J$ factors; the line study uses seven: machine speed, reliability, buffer capacity, crew skill, number of shifts, supplier quality and product mix. A repository $\mathcal{I}=\{1,\dots,N\}$ holds explicit knowledge items. Each item records its proposition, units, tolerance, source support, the operating conditions it depends on, and the consequence of reusing it wrongly. A numerical item is a predicate on a target statistic $T_i(\mathbf{x})$; a relational item is a sign or ordering predicate. The latent validity of item $i$ is

$$Y_i = \mathbf{1}\{\ell_i \le T_i(\mathbf{x}) \le u_i\}, \qquad Y_i \in \{0,1\}. \tag{1}$$

In retrospective experiments, $Y_i$ is estimated from withheld observations or independent simulation replications. Labels are therefore reference estimates, not definitive truths about long-run production. Source intervals must themselves be supported by data: a narrow interval estimated from few source observations can be invalid even on the source asset.

*Running example.* Item $i$ states: "Changeover at Station 3 takes 18–22 min." After the Station 3 machine is replaced and crew rosters change, the item depends on crew skill and product mix (Table 3). A 20-minute trial changeover costs one unit of engineering effort. If the trial passes, confidence in item $i$ rises; under the latent-pattern model, confidence in items that historically held or failed together with it changes as well. The planner then decides whether to reuse the item, test something else, or refer it.

: Table 2. Notation.

| Symbol | Meaning |
|---|---|
| $\mathcal{I}=\{1,\dots,N\}$ | knowledge items (propositions) |
| $\mathcal{F}$, $J$ | contextual factors and their number |
| $\mathbf{x}^0,\ \mathbf{x}$ | source and target context |
| $Y_i\in\{0,1\}$ | latent validity of item $i$ in the target |
| $A_{ij}\in\{0,1\}$; $\mathcal{N}(i)$ | dependency mask; factors relevant to item $i$ |
| $a=(i,e)$; $c_a$, $d_a$ | validation action on item $i$ with evidence type $e$; cost and duration |
| $r_i\in\{0,1\}$ | terminal decision: reuse (1) or refer to engineers (0) |
| $N^{\mathrm{IR}}, N^{\mathrm{CR}}, N^{\mathrm{LV}}$ | incorrect reuse, correct reuse, lost valid knowledge |
| $C^{\mathrm{IR}}, C^{\mathrm{LV}}$ | unit costs of incorrect reuse and lost valid knowledge |
| $\eta,\ \kappa,\ H$ | risk budget, recovery target, duration horizon |
| $s=1,\dots,S$; $\omega_s$ | historical archive episodes; latent-pattern weights |
| $p_i^0,\ p_i(h),\ \underline{p}_i(h)$ | prior marginal; posterior after history $h$; screened posterior |
| $g_i$, $\tau_i$, $\delta_i$ | shift warning, warning cutoff, warning discount |
| $\alpha$, $\lambda$ | item-level risk limit; recovery incentive |

### 3.2 Contextual dependency graph

A bipartite graph $G=(\mathcal{F}\cup\mathcal{I},E)$ links factors to items. The mask $A_{ij}=1$ if factor $j$ is considered relevant to item $i$, and $\mathcal{N}(i)=\{j:A_{ij}=1\}$. Several items may share a factor, and several factors may affect one item. The links encode engineering judgment about plausible dependence, not proven causal effects. Table 3 gives the mask used in the line study.

: Table 3. Assumed engineering dependencies in the line study, repeated at each of five stations.

| Item category | Speed | Reliability | Buffer | Crew | Shifts | Supplier | Mix |
|---|---|---|---|---|---|---|---|
| Processing time | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| Changeover duration | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| Availability | 1 | 1 | 0 | 1 | 1 | 0 | 1 |
| Utilization | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Scrap rate | 0 | 0 | 0 | 0 | 0 | 1 | 0 |

### 3.3 Actions, outcomes and objective

At step $t$, a validation action $a_t=(i,e)$ queries item $i$ with evidence type $e$, at cost $c_a$ and duration $d_a$, and returns positive or negative evidence with a likelihood that depends on $Y_i$. Validation may stop at any time. Each item then receives a terminal decision $r_i$. The outcome counts are

$$N^{\mathrm{IR}}=\sum_{i} r_i(1-Y_i), \qquad N^{\mathrm{CR}}=\sum_{i} r_i Y_i, \qquad N^{\mathrm{LV}}=\sum_{i}(1-r_i)Y_i. \tag{2}$$

Economic loss differs from classification error, because incorrect reuse may be far more damaging than unnecessary review. For a policy $\pi$, the expected cost is

$$J(\pi)=\mathbb{E}_\pi\Big[\sum_t c_{a_t} + C^{\mathrm{IR}}N^{\mathrm{IR}} + C^{\mathrm{LV}}N^{\mathrm{LV}}\Big] + \frac{n_h c_h}{L}, \tag{3}$$

where the last term amortizes the cost $c_h$ of each of $n_h$ historical records over $L$ future deployments. Because minimizing (3) alone may refer every item, we state the operational problem with explicit targets:

$$\min_\pi J(\pi) \quad \text{s.t.} \quad \mathbb{E}_\pi[N^{\mathrm{IR}}]\le\eta, \quad \mathbb{E}_\pi[N^{\mathrm{CR}}]\ge\kappa, \quad \sum_t d_{a_t}\le H. \tag{4}$$

The constraints in (4) bound population expectations, not individual episodes. For safety-critical items, episode-level controls are also required. The formulation allows a target pair $(\eta,\kappa)$ to be declared infeasible rather than quietly relaxed; Section 6.4 reports such a case.

## 4. Methodology

Figure 1 shows the architecture. Historical changes and the target context feed a validity model (Section 4.1). Observed evidence updates it (Section 4.2). Local shift warnings and a conservative screen limit reuse in unfamiliar contexts (Section 4.3). A screening rule makes terminal decisions (Section 4.4), and a lookahead planner selects evidence (Section 4.5). Section 4.6 gives the exact benchmark.

![Figure 1. Architecture of the validation framework. Historical changes and the target context determine a context-weighted validity model; evidence selected by the planner updates the posterior until the planner stops and each item is reused or referred to engineers.](figures/main/Fig1_architecture.png){width=100%}

### 4.1 Context-weighted latent-pattern validity model

A fixed-graph reference model assigns every item a common prior validity of 0.6 and assumes strong positive dependence within groups. We instead learn the distribution of validity patterns from an archive of $S$ historical context–validity pairs $(\mathbf{x}^{(s)},\mathbf{y}^{(s)})$. Contexts are standardized using training records only. For each item, a distance is computed over its relevant factor subspace:

$$D_i\big(\mathbf{x},\mathbf{x}^{(s)}\big)=\frac{\big\|(\tilde{\mathbf{x}}-\tilde{\mathbf{x}}^{(s)})_{\mathcal{N}(i)}\big\|_2}{\sqrt{|\mathcal{N}(i)|}}. \tag{5}$$

The local weight of episode $s$ for item $i$ is proportional to $\exp(-D_i)$; let $v_i^{(s)}$ denote its normalized value. The smoothed local marginal is $p_i^0=(S\sum_s v_i^{(s)}y_i^{(s)}+2)/(S+4)$, a regularized estimate rather than a credible interval. To preserve joint dependence, a latent index $Z$ over archive patterns has weights $\omega_s\propto\exp(-\mathrm{mean}_i D_i)$. Pattern-conditional validity probabilities shrink the archived outcome toward the local marginal, $\theta_{is}=\mathrm{clip}(0.65\,y_i^{(s)}+0.35\,p_i^0,\ 0.015,\ 0.985)$, giving

$$P(\mathbf{Y}=\mathbf{y}\mid\mathbf{x})=\sum_{s}\omega_s(\mathbf{x})\prod_i\theta_{is}^{y_i}(1-\theta_{is})^{1-y_i}. \tag{6}$$

Model (6) is a kernel-weighted empirical mixture. It is not a fully Bayesian hierarchical model: the bandwidth and shrinkage constants are fixed, and Section 6.6 examines their influence. Its value is that it defines a normalized joint distribution, so evidence on one item updates others through the shared latent pattern. Engineering dependencies enter through the distances; the mixture can also capture empirical cross-item associations without a direct graph edge. An *independent* variant replaces (6) by independent Bernoulli marginals $p_i^0$. Because the mixture need not reproduce exactly those marginals, the comparison changes both dependence and some marginal calibration. We return to this point in Section 7.3.

### 4.2 Evidence likelihood and posterior update

For each item, the joint distribution of its observed evidence channels given validity is estimated from the archive by Laplace-smoothed categorical counts. This captures dependence between short and extended observations of the same item. Given a partial history $h_i$, summing over unobserved channels yields $L_i(y;h_i)$. Evidence on different items is conditionally independent given $\mathbf{Y}$. With $m_{is}=\theta_{is}L_i(1)+(1-\theta_{is})L_i(0)$, the posterior is

$$\omega_s(h)=\frac{\omega_s\prod_i m_{is}}{\sum_r\omega_r\prod_i m_{ir}}, \qquad p_i(h)=\sum_s\omega_s(h)\frac{\theta_{is}L_i(1)}{m_{is}}. \tag{7}$$

One observation updates its own item's likelihood and the mixture weights, and through the weights changes confidence in untested items. Computations use log-normalizers. The predictive probability of a prospective outcome is the ratio of child and parent marginal likelihoods, so the planner can score evidence that affects many items.

### 4.3 Persistent local shift warnings and conservative screen

For item $i$, a warning is raised when the target context is far from every training context on the factors relevant to that item:

$$g_i=\mathbf{1}\Big\{\min_s D_i\big(\mathbf{x},\mathbf{x}^{(s)}\big)>\tau_i\Big\}, \tag{8}$$

where $\tau_i$ is the 95th percentile of leave-one-out nearest distances in training, floored at 0.01. Warnings persist for the whole validation episode, so a few favourable observations cannot erase evidence that the context is unfamiliar. A *global* variant replaces all $g_i$ by their logical OR.

A conservative fallback marginal starts at $p_i^-=p_i^0(1-\delta_i)$, with $\delta_i=0.35$ if $g_i=1$ and $0.05$ otherwise. It is updated with the same likelihoods. The screened posterior $\underline{p}_i(h)$ is the minimum of the mixture posterior and the fallback posterior. This is a pointwise lower envelope of two model-based estimates, not a calibrated lower confidence bound.

### 4.4 Terminal screening rule

Items are sorted by $\underline{p}_i$ in decreasing order and accepted greedily while

$$1-\underline{p}_i\le\alpha \quad\text{and}\quad \sum_i r_i\,(1-\underline{p}_i)\le\eta, \tag{9}$$

provided every item with an active warning has at least one direct observation. With equal item weights this greedy rule maximizes the number of accepted items subject to (9). With heterogeneous item values it is a heuristic. In the integrated study $\alpha=0.25$ and $\eta=1.5$, so (9) limits the posterior expected number of incorrect reuses, not the probability of any error. Section 6.6 examines tighter settings.

### 4.5 Two-step lookahead evidence planner

The ideal planning problem over belief state $b$ is the finite-horizon Bellman recursion

$$V_k(b)=\min\Big\{\mathcal{L}_\lambda(b),\ \min_a\Big[c_a+\sum_e P(e\mid b,a)\,V_{k-1}(b')\Big]\Big\}, \tag{10}$$

with terminal loss

$$\mathcal{L}_\lambda(h)=\sum_i\Big[C^{\mathrm{IR}}r_i\big(1-p_i(h)\big)+\big(C^{\mathrm{LV}}+\lambda\big)(1-r_i)\,p_i(h)\Big], \tag{11}$$

where $r_i$ follows rule (9) [[TO CONFIRM: whether $p_i$ in (11) is the nominal or the screened posterior in the code]]. The incentive $\lambda$ penalizes referral of likely-valid items. It is a Lagrangian surrogate for the recovery constraint in (4). It is excluded from reported cost and does not guarantee a minimum recovery. We set $\lambda=8$ for all learned policies.

Solving (10) exactly is intractable for realistic $N$. Algorithm 1 approximates it with a two-step beam search. Table 4 lists the evidence channels.

**Algorithm 1.** Two-step lookahead validation policy.

```
Input:  archive, mask A, target context x, channels,
        limits (16 actions, H = 24 duration units)
Fit on training data only:
        standardization, distances D_i, cutoffs tau_i,
        patterns (omega_s, theta_is), likelihoods L_i
Init:   history h = {}; warnings g_i by (8); posterior by (7)
repeat
    p_i(h), screened p_low_i(h); rule (9); loss L(h) by (11)
    score every admissible action by one-step loss reduction
    for each of the 3 best first actions:
        evaluate the best second action, or stopping
    a* = first action of the best two-step branch
    if gain(a*) <= 0 or a limit is reached: stop
    observe evidence of a*; update h and posterior by (7)
end
Reuse the items accepted by rule (9); refer all others
```

: Table 4. Evidence channels. Costs and durations are scenario assumptions.

| Channel | Available in | Cost | Duration | Likelihood |
|---|---|---|---|---|
| One-record (short) observation | MiniFab | 0.25 | 1 | learned |
| Three-record (extended) observation | MiniFab | 0.75 | 3 | learned jointly with short |
| Recorded summary | Line, CNC | 1.00 | 1 | learned |
| Targeted test (simulated) | all | 2.00 | 2 | symmetric, accuracy 0.92 |

Each action reveals one statistic, even when several statistics could come from one physical run. Shared set-ups, parallel observation and waiting losses are not modelled. The targeted channel is simulated from reference validity with 8% independent label noise. It is an idealized intervention used only in the *hybrid* sensitivity policy, not a physical test.

### 4.6 Exact finite benchmark

For a finite model set $\mathcal{M}$ and short evidence horizon, an exact benchmark avoids enumerating deterministic policies. Let $s$ be an evidence-count state and $P_0$ a reference process with equally likely binary outcomes, and let $\rho_m(s)=P_m(h)/P_0(h)$ be the likelihood ratio of model $m$. When likelihood ratios depend only on $s$, one reference occupancy $\mu(s,a)$ represents a randomized policy under every model (Altman, 1999). With stop occupancy $\nu(s)$ and acceptance occupancy $0\le z_i(s)\le\nu(s)$:

$$\sum_a\mu(s,a)+\nu(s)-\sum_{s',a'}P_0(s\mid s',a')\,\mu(s',a')=\mathbf{1}\{s=s_0\}, \tag{12}$$

$$N^{\mathrm{IR}}_m=\sum_s\rho_m(s)\sum_i z_i(s)\big(1-p_{im}(s)\big)\le\eta,\qquad N^{\mathrm{CR}}_m=\sum_s\rho_m(s)\sum_i z_i(s)\,p_{im}(s)\ge\kappa\quad\forall m. \tag{13}$$

The linear program minimizes model-weighted expected cost subject to (12)–(13). It is exact over randomized policies for the stated model family, up to solver tolerance. Larger instances are decomposed into independent groups, which does not establish global optimality under overlapping dependencies. Because the benchmark permits randomized reuse, it bounds what any policy, including Algorithm 1, can achieve on the same instance.

## 5. Experimental design

### 5.1 Overview

Table 5 maps each research question to its experiment. All costs use $C^{\mathrm{IR}}=10$ and $C^{\mathrm{LV}}=2$ unless stated otherwise. Results are means per validation episode. Time-correlated sensor rows are never treated as independent manufacturing changes.

: Table 5. Research questions and experiments.

| RQ | Experiment | Environment(s) | Key comparison |
|---|---|---|---|
| RQ1 | Controlled dependency study | 12 binary items in 3 groups | Fixed graph vs independent vs adaptive (Bayesian averaging) under 5 true structures |
| RQ2 | Shift-guard study | Five-station line, 400 fresh scenarios | Unguarded vs global vs local warnings vs validate-all |
| RQ3 | Integrated evaluation | Line, HERMLE, Spinner, MiniFab | Matched factorial ablation (Table 7) |
| RQ4 | Calibration-based selection | Same as RQ3 | Policy chosen on calibration data, checked on held-out data |
| — | Exact benchmark and value of history | 3-item and 25-item instances | Robust LP vs greedy; history acquisition cost |

### 5.2 Environments and data

**Controlled probability study.** Twelve binary items in three groups share a binary latent factor that shifts group validity around 0.6. The true dependence is independent, weak, strong, mixed, or strong with wrong links. There are 500 paired scenarios per condition, three budgets and nine policies (67,500 evaluations).

**Five-station stochastic line.** A serial line with finite buffers, two product types, random arrivals, gamma-distributed processing and set-up times, breakdown delays and scrap. Source intervals use 40 replications and approximately 15% tolerances with metric-specific floors. The 25 propositions are processing time, changeover duration, availability, utilization and scrap at each station. Reference labels use 12 independent replications per scenario, distinct from the 2 evidence replications. Training and calibration archives contain equipment, relocation and combined changes. The test set adds an unfamiliar crew/supplier regime. The simulator is checked for job conservation, buffer capacity and utilization bounds but has not been validated against a physical line.

**Five-axis CNC data.** We use two public datasets: HERMLE C600 U, 13 production series and 190,046 rows (Schmitt & Engelmann, 2024); and Spinner U5-620, 30 changeover/production pairs and 52,026 rows over three days (Martinez et al., 2025). Each machine has eight items. Six are numerical (production and non-production spindle activity, mean spindle speed, door-open fraction), with ranges set to the source 10th–90th percentiles plus small padding. Two are directional contrasts. First-half phase measurements provide evidence and second-half measurements provide reference labels. The records do not contain the contextual factors, so context is held constant and contextual discrimination is disabled. Differences in product, controller and environment confound the machine change.

**Intel MiniFab.** We use published output of an AnyLogic implementation of the five-machine, six-step reentrant MiniFab (Singgih, 2021; see also Ramírez-Hernández & Fernandez, 2009): 10,086 weekly rows, 42 numerical variables and a binary throughput label. The 16 items are queue, utilization and step-occupancy statistics for each machine, plus a throughput success rate of at least 75%. Consecutive 12-record blocks provide four context, four validation and four reference records. Contexts are output proxies rather than measured reconfiguration factors. Blocks follow file order and may cross simulation-seed boundaries.

: Table 6. Data partitions (episodes) and integrated-evaluation subsets. Line and MiniFab are deterministically subsampled for computational tractability; all CNC held-out sessions are used.

| Environment | Items | Training | Calibration | Evaluation | Integrated evaluation |
|---|---|---|---|---|---|
| Line | 25 | 120 | 120 | 200 | 48 |
| MiniFab | 16 | 252 | 168 | 252 | 48 |
| Spinner (target) | 8 | 6 | 15 | 9 | 9 |
| HERMLE (target) | 8 | 6 | 3 | 4 | 4 |

### 5.3 Policies and factorial ablation

Table 7 defines the policies. The learned policies form a matched ablation. *Unified 2-step* vs *Independent 2-step* isolates the prior model; *Unified 1-step* vs *Global guard 1-step* isolates the warning type; *Unified 2-step* vs *Unified 1-step* isolates lookahead. All learned policies use the same archives, channels, stopping rule and parameters. Two reference policies bracket them. The *fixed graph* uses assumed parameters and a fixed budget of eight actions. *Validate all* queries the first observed channel for every item. The *hybrid* policy adds the simulated targeted channel and is reported only as a sensitivity analysis.

: Table 7. Policies compared in the integrated evaluation.

| Policy | Prior model | Shift warnings | Lookahead | Evidence |
|---|---|---|---|---|
| Fixed graph | assumed graph, prior 0.6 | none | fixed 8 actions | observed |
| Independent 2-step | independent marginals | local | two-step | observed |
| Global guard 1-step | latent-pattern mixture | global | one-step | observed |
| Unified 1-step | latent-pattern mixture | local | one-step | observed |
| Unified 2-step | latent-pattern mixture | local | two-step | observed |
| Hybrid 2-step (sensitivity) | latent-pattern mixture | local | two-step | observed + simulated targeted |
| Validate all | — | — | all items once | observed |

### 5.4 Metrics, parameters and statistical analysis

We report mean cost per episode (validation cost plus $C^{\mathrm{IR}}N^{\mathrm{IR}}+C^{\mathrm{LV}}N^{\mathrm{LV}}$), incorrect reuse $N^{\mathrm{IR}}$, correct reuse $N^{\mathrm{CR}}$, number of queries, and the share of episodes with at least one incorrect reuse. The last metric separates expected error counts from episode failure rates. Table 8 lists parameter settings.

: Table 8. Parameter settings and their basis.

| Parameter | Value | Basis |
|---|---|---|
| $C^{\mathrm{IR}}$, $C^{\mathrm{LV}}$ | 10, 2 | scenario assumption; incorrect reuse taken as five times as costly as lost knowledge |
| Item / aggregate risk limits $\alpha$, $\eta$ | 0.25, 1.5 | chosen on exploratory data; varied in Section 6.6 |
| Recovery incentive $\lambda$ | 8 | chosen on exploratory data; varied in Section 6.6 |
| Shrinkage in $\theta_{is}$ | 0.65 / 0.35; clip [0.015, 0.985] | regularization; varied in Section 6.6 |
| Warning cutoff $\tau_i$ | 95th percentile of leave-one-out distances | conventional tail cutoff |
| Warning discount $\delta_i$ | 0.35 (warned), 0.05 (not warned) | conservative design choice; varied in Section 6.6 |
| Action / duration limits | 16 actions, 24 duration units | computational budget |
| Simulated targeted accuracy | 0.92 | hypothetical; hybrid sensitivity only |

Policies are evaluated on identical episodes, so we compare them by paired differences. [[TO COMPLETE A1: report 95% paired bootstrap confidence intervals (10,000 resamples over episodes) for each ablation contrast in Table 11, and Wilcoxon signed-rank p-values with Holm correction across contrasts.]] For HERMLE (n = 4) and Spinner (n = 9) the samples are too small for inference, and those results are reported descriptively. Parameters were informed by exploratory runs and were not preregistered.

## 6. Results

### 6.1 RQ1: Value and risk of dependency structure

Table 9 shows that a fixed strong-dependency graph is the cheapest policy only when strong dependence is true (15.59). Under independent, weak or wrongly linked structures it is the most expensive. Adaptive Bayesian averaging over candidate strengths improves on the fixed graph in those conditions, but independent inference remains a strong comparator, best in three of five conditions. Hierarchical learning from multiple historical changes distinguishes stronger from weaker shared effects but performs poorly when those effects disappear in the target. Historical structure therefore cannot be treated as unconditionally transferable.

: Table 9. Controlled study: mean cost per episode at budget 8 (500 paired scenarios per condition). Lowest cost per row in bold.

| True dependency | Fixed graph | Independent | Adaptive |
|---|---|---|---|
| Independent | 20.916 | **17.332** | 17.876 |
| Weak | 20.128 | **17.652** | 17.796 |
| Mixed | 18.216 | 17.528 | **16.992** |
| Strong | **15.592** | 17.248 | 16.308 |
| Wrong links | 19.020 | **17.536** | 18.044 |

### 6.2 RQ2: Local versus global shift warnings

Figure 2 and Table 10 report 400 fresh scenarios from the line with a single observed channel. Under the unfamiliar crew/supplier shift, unguarded online adaptation reuses invalid knowledge heavily: incorrect reuse is 3.775 items and cost is 44.112. Local warnings reduce incorrect reuse to 0.050 and cost to 15.625, while correct reuse is essentially unchanged (14.538 to 14.638). Under an extreme equipment change, a global guard refers nearly everything (cost 36.400). The local guard costs 21.587 and raises correct reuse from 5.838 to 15.775 relative to the global guard. In that condition, however, unguarded adaptation is cheapest (7.263) with no observed incorrect reuse. Local warnings are therefore the best compromise across conditions but not the best policy in every condition.

![Figure 2. Shift-guard study: mean cost per episode by type of system change (400 scenarios, single observed channel). Local warnings avoid the failure of unguarded reuse under unfamiliar shifts and the over-referral of a global guard under extreme equipment change.](figures/main/Fig2_guard_study.png){width=100%}

: Table 10. Shift-guard study: mean cost per episode.

| Change scenario | Unguarded online | Global guard | Local guard | Validate all |
|---|---|---|---|---|
| Equipment | 13.550 | 13.550 | **13.475** | 26.925 |
| Relocation | **7.862** | 11.238 | 9.512 | 28.725 |
| Combined | **14.600** | **14.600** | 14.613 | 37.500 |
| Crew/supplier | 44.112 | 15.700 | **15.625** | 26.700 |
| Extreme equipment | **7.263** | 36.400 | 21.587 | 26.525 |

### 6.3 RQ3: Integrated evaluation and component contributions

Table 11 reports all policies in all four environments, and Figure 3 plots cost against correct reuse. Two results stand out.

*Learned policies dominate the fixed graph on the line.* Unified 2-step reduces cost from 32.42 to 16.67 and raises correct reuse from 4.52 to 14.98 items, with similar incorrect reuse (0.15 vs 0.17). The fixed graph is, however, a weak reference: on the line and on HERMLE it costs more than validating everything. The more informative comparisons are within the matched ablation.

*Within the ablation, component effects are small.* Table 12 lists the paired contrasts. On the line, the latent-pattern prior lowers cost by 0.75 relative to the independent prior, mainly through fewer queries (−0.92), and leaves correct and incorrect reuse unchanged. Local rather than global warnings lower cost by 0.83 and raise correct reuse by 0.46 items. Lookahead changes cost by only −0.06. On MiniFab, the prior and lookahead effects are negligible. Local warnings raise correct reuse by 0.61 items but also incorrect reuse by 0.11. On both CNC datasets all learned policies make identical decisions and acquire no evidence (zero queries). With eight items, constant context and a unit-cost channel, the planner never finds a query worth its cost. The CNC results therefore test the learned prior, not the sequential planner.

MiniFab is the hardest environment. Every learned policy costs more than the fixed graph (30.17–30.58 vs 28.82), and 69–77% of learned-policy episodes contain at least one incorrect reuse. Validating every item does not help: it yields the highest incorrect reuse (2.02) and an 81% episode failure rate. This indicates that the available short observations predict held-out validity poorly. The simulated targeted channel raises correct reuse to 10.23 items, showing that the bottleneck is evidence quality rather than planning. This gain is conditional on the assumed 92% accuracy.

![Figure 3. Integrated evaluation: mean cost versus mean correct reuse per episode. Points toward the upper left are better. *Hybrid uses a simulated targeted channel and is a sensitivity analysis.](figures/main/Fig3_cost_recovery.png){width=100%}

: Table 11. Integrated evaluation, held-out episodes: mean cost, incorrect reuse ($N^{\mathrm{IR}}$), correct reuse ($N^{\mathrm{CR}}$), queries, and percentage of episodes with any incorrect reuse. *Hybrid uses simulated evidence.

| Environment | Policy | Cost | $N^{\mathrm{IR}}$ | $N^{\mathrm{CR}}$ | Queries | Any wrong (%) |
|---|---|---|---|---|---|---|
| **Line (n = 48)** | Fixed graph | 32.42 | 0.15 | 4.52 | 8.00 | 12.5 |
| | Independent 2-step | 17.42 | 0.17 | 15.06 | 13.88 | 16.7 |
| | Global guard 1-step | 17.56 | 0.17 | 14.19 | 12.27 | 16.7 |
| | Unified 1-step | 16.73 | 0.17 | 14.65 | 12.35 | 16.7 |
| | Unified 2-step | 16.67 | 0.17 | 14.98 | 12.96 | 16.7 |
| | Hybrid 2-step* | 17.44 | 0.19 | 15.04 | 13.40 | 16.7 |
| | Validate all | 30.00 | 0.46 | 15.79 | 25.00 | 33.3 |
| **MiniFab (n = 48)** | Fixed graph | 28.82 | 0.77 | 2.40 | 8.00 | 60.4 |
| | Independent 2-step | 30.17 | 1.69 | 5.50 | 1.83 | 77.1 |
| | Global guard 1-step | 30.58 | 1.60 | 4.81 | 1.38 | 68.8 |
| | Unified 1-step | 30.51 | 1.71 | 5.42 | 1.54 | 75.0 |
| | Unified 2-step | 30.48 | 1.71 | 5.46 | 1.79 | 77.1 |
| | Hybrid 2-step* | 35.18 | 1.62 | 10.23 | 8.02 | 72.9 |
| | Validate all | 37.08 | 2.02 | 5.27 | 16.00 | 81.2 |
| **Spinner (n = 9)** | Fixed graph | 14.89 | 0.44 | 0.89 | 8.00 | 44.4 |
| | All learned (observed evidence) | 6.89 | 0.56 | 1.44 | 0.00 | 33.3 |
| | Hybrid 2-step* | 9.33 | 0.56 | 1.89 | 1.89 | 33.3 |
| | Validate all | 19.33 | 1.00 | 1.44 | 8.00 | 77.8 |
| **HERMLE (n = 4)** | Fixed graph | 14.50 | 0.00 | 0.75 | 8.00 | 0.0 |
| | All learned (observed evidence) | 6.00 | 0.00 | 1.00 | 0.00 | 0.0 |
| | Hybrid 2-step* | 8.50 | 0.00 | 3.75 | 4.00 | 0.0 |
| | Validate all | 13.50 | 0.25 | 2.50 | 8.00 | 25.0 |

: Table 12. Matched ablation contrasts (difference in means; negative cost is better, positive $N^{\mathrm{CR}}$ is better). [[TO COMPLETE A1: add 95% paired bootstrap CIs.]]

| Environment | Contrast | Δ Cost | Δ $N^{\mathrm{IR}}$ | Δ $N^{\mathrm{CR}}$ | Δ Queries |
|---|---|---|---|---|---|
| Line | Prior: latent-pattern − independent (2-step) | −0.75 | 0.00 | −0.08 | −0.92 |
| Line | Warnings: local − global (1-step) | −0.83 | 0.00 | +0.46 | +0.08 |
| Line | Lookahead: two-step − one-step (unified) | −0.06 | 0.00 | +0.33 | +0.61 |
| MiniFab | Prior: latent-pattern − independent (2-step) | +0.31 | +0.02 | −0.04 | −0.04 |
| MiniFab | Warnings: local − global (1-step) | −0.07 | +0.11 | +0.61 | +0.16 |
| MiniFab | Lookahead: two-step − one-step (unified) | −0.03 | 0.00 | +0.04 | +0.25 |

### 6.4 RQ4: Calibration-based selection against targets

To test whether targets can be met out of sample, we select the lowest-cost unified policy (one- or two-step) on calibration data that matches the fixed graph's calibration recovery and risk. Randomized mixtures with blind reuse are not allowed, and if no candidate is feasible no policy is selected. Table 13 shows that selection succeeds and the targets hold on held-out data for the line, HERMLE and Spinner. For HERMLE, the calibration recovery target is zero, so the check is trivial. On MiniFab no candidate meets the targets, and we report the target pair as infeasible within this candidate set rather than relaxing it. This is a restricted candidate selection, not proof that the targets are infeasible for every policy.

: Table 13. Calibration-based selection with held-out checks. Targets are the fixed graph's calibration recovery (min. $N^{\mathrm{CR}}$) and risk (max. $N^{\mathrm{IR}}$).

| Environment | Selected policy | Target min. $N^{\mathrm{CR}}$ | Target max. $N^{\mathrm{IR}}$ | Test $N^{\mathrm{CR}}$ | Test $N^{\mathrm{IR}}$ | Targets met |
|---|---|---|---|---|---|---|
| Line | Unified 1-step | 4.83 | 0.19 | 14.65 | 0.17 | Yes |
| Spinner | Unified 1-step | 1.20 | 0.60 | 1.44 | 0.56 | Yes |
| HERMLE | Unified 1-step | 0.00 | 0.00 | 1.00 | 0.00 | Yes (trivial) |
| MiniFab | none feasible | 2.25 | 0.77 | — | — | No |

### 6.5 Exact benchmark and the value of historical data

Table 14 reports the exact and decomposed robust LPs. For 25 items with 25 observations, the grouped robust policy reduces cost from 40.777 to 33.140 relative to a fixed greedy policy at the same worst-case expected recovery (7.649). It also reduces worst-case incorrect reuse from 1.150 to 0.883, with 30% fewer tests. Average recovery falls from 8.998 to 8.404, so the robust policy does not dominate at every operating point. When uncertainty about marginal validity and observation accuracy is widened, the maximum feasible recovery at risk 0.75 falls to approximately 3.710. This illustrates how quickly feasibility erodes when the model is uncertain. [[TO COMPLETE A2: run Algorithm 1 on the 3-item and 25-item instances and report its optimality gap relative to the LP, plus runtime of Algorithm 1 versus N.]]

: Table 14. Exact (3-item) and decomposed (25-item) robust LP benchmarks: synthetic expected values.

| Model / policy | Mean cost | Worst-case $N^{\mathrm{IR}}$ | Worst-case $N^{\mathrm{CR}}$ | Mean tests |
|---|---|---|---|---|
| 3-item exact robust | 3.702 | 0.029 | 0.650 | 2.086 |
| 25-item fixed greedy | 40.777 | 1.150 | 7.649 | 25.000 |
| 25-item grouped robust | 33.140 | 0.883 | 7.649 | 17.441 |

Historical data have a cost that the integrated evaluation does not charge. In the 3-item model under strong dependence, 20 and 100 historical records reduce the online cost from 3.598 to 3.531 and 3.484. At 0.6 per record amortized over 100 deployments, they add 0.12 and 0.60 per deployment, so learning without history is cheapest at this horizon. The 20-record archive breaks even only after approximately 180 deployments. The value of a historical archive therefore depends on how often the organization reconfigures.

### 6.6 Sensitivity analysis

[[TO COMPLETE A3: on the line and MiniFab calibration sets, vary (i) the cost ratio $C^{\mathrm{IR}}/C^{\mathrm{LV}}\in\{2,5,10,20\}$; (ii) $\alpha\in\{0.05,0.10,0.25\}$ and $\eta\in\{0.25,0.5,1.0,1.5\}$; (iii) $\lambda\in\{0,2,4,8,16\}$; (iv) $\delta_i$ for warned items in $\{0.15,0.35,0.55\}$; (v) the shrinkage weight 0.65 in $\{0.5,0.65,0.8\}$. Present the resulting risk–recovery frontier ($N^{\mathrm{IR}}$ vs $N^{\mathrm{CR}}$) for Unified 2-step and Independent 2-step in one figure, and state whether the ranking in Table 12 changes.]]

## 7. Discussion

### 7.1 When does dependency-aware validation pay off?

The results support a conditional answer rather than universal dominance of any policy:

- **Assumed dependency structure pays off only when it is right.** A fixed strong graph is best when strong dependence holds and worst under weak, independent or wrongly linked structure (Table 9). Assumed structure is therefore a liability unless it is checked against historical data.
- **Item-specific shift warnings are worth adopting.** Local warnings prevented the largest losses of unguarded reuse under unfamiliar shifts while referring far fewer valid items than a global guard (Table 10). They were also the ablation component with the largest recovery gain in the integrated evaluation (Table 12). Under extreme but benign changes, any guard is unnecessarily cautious.
- **Learned cross-item dependence adds little when histories are short or evidence is weak.** The latent-pattern prior saved queries on the line but did not improve decisions, and it changed nothing on CNC or MiniFab. This agrees with the CNC and MiniFab analyses in Appendix A, where learned joint and independent models made identical aggregate decisions. Shared latent patterns help only if the associations persist into the target system.
- **Evidence quality bounds what planning can achieve.** Lookahead adds little when available observations predict held-out validity poorly, as on MiniFab. There, a more informative (simulated) test would roughly double recovery. Investment in better tests may matter more than investment in smarter test selection.

### 7.2 Managerial implications

For practitioners, the framework suggests a staged adoption:

1. Record each proposition with its provenance, tolerance, relevant context and consequence of incorrect reuse. Without this, item-level decisions are not possible.
2. Start with calibrated independent priors and local shift warnings. These capture most of the benefit observed here at the lowest modelling cost.
3. Add learned cross-item dependence only when an archive of comparable past changes exists and its associations are stable.
4. Report a risk–recovery frontier rather than a single recommendation when contexts are unfamiliar, and declare targets infeasible when no policy meets them.

High-consequence propositions should require stronger evidence than routine numerical assumptions, and engineers remain responsible for final decisions in safety-critical use.

### 7.3 Limitations

*Internal validity.* Dependency masks and likelihood families are assumptions. Reference labels from finite replications or later records are noisy. The integrated evaluation reuses stored partitions with deterministic subsampling. Parameters were informed by exploratory runs. The independent ablation changes both dependence and marginal calibration, so its contrast is not a perfectly isolated test of dependence.

*External validity.* The line is synthetic. MiniFab is published simulation output with proxy contexts and unknown seed identities. The CNC data cover two machines over few days, without controlled replacement or relocation, and the CNC study cannot test contextual discrimination because the records do not include contextual factors.

*Economic validity.* Validation, incorrect-reuse and lost-knowledge costs are normalized assumptions. Shared set-ups and parallel tests are simplified. The targeted channel is simulated, so its 92% accuracy is hypothetical.

*Methodological validity.* The LP is exact only for its small model family. The screened posterior is a heuristic lower envelope, not a calibrated confidence bound, and the recovery incentive does not guarantee recovery in any episode. None of the reported risk levels is a distribution-free safety guarantee.

## 8. Conclusions and future research

Manufacturing knowledge validation after system change can be modelled as a sequential decision about individual, testable propositions rather than a wholesale choice between copying and revalidating everything. A contextual dependency graph identifies exposure, a context-weighted validity model quantifies uncertainty, item-specific shift warnings guard against unfamiliar contexts, and a lookahead planner selects evidence by its expected effect on reuse decisions. Across a controlled study, a stochastic line, two CNC datasets and the MiniFab benchmark, learned policies clearly improved on a fixed dependency graph. Within a matched ablation, local shift warnings gave the most consistent benefit, while learned cross-item dependence and lookahead added little. On MiniFab, no learned policy met the risk and recovery targets.

Four directions follow. First, an independent prospective study with fixed hyperparameters and a third machine or plant would test external validity. Second, controlled perturbations of the dependency graph (10%, 20% and 30% of edges removed or added) would quantify robustness to engineering misspecification. Third, distribution-free risk control (Bates et al., 2021; Angelopoulos et al., 2025) could be adapted to grouped, temporally dependent validation data to replace heuristic posterior limits with guarantees. Fourth, real targeted tests, shadow-mode operation and expert assessment, each with measured cost and accuracy, would replace the simulated channel and move the framework from a research prototype toward industrial use.

## Appendix A. Additional analyses under an alternative protocol

The analyses in this appendix use a different protocol from Section 6.3: different splits, direction-balanced CNC folds and the full 252 MiniFab evaluation blocks. They are not directly comparable to Table 11 and are reported for completeness.

**CNC.** With broad source ranges, mean validity of the six numerical items is 7.8% for HERMLE→Spinner and 25.6% for Spinner→HERMLE. The two directional predicates have mean validity 91.7% and 96.2%. Relational knowledge therefore transferred far better than numerical thresholds. With two machines and two relational items, this is a hypothesis-generating observation. Table A1 shows that learned independent and learned joint models make identical aggregate decisions, and a robust policy halves the number of tests with the same decisions.

: Table A1. CNC study, direction-balanced means on 31 held-out sessions.

| Policy | Cost | $N^{\mathrm{IR}}$ | $N^{\mathrm{CR}}$ | Tests |
|---|---|---|---|---|
| Adaptive | 12.732 | 0.342 | 0.143 | 4.000 |
| Fixed | 11.476 | 0.271 | 0.414 | 4.000 |
| Learned independent | 6.988 | 0.104 | 1.824 | 4.000 |
| Learned joint | 6.988 | 0.104 | 1.824 | 4.000 |
| Robust (matched recovery) | 4.991 | 0.104 | 1.824 | 2.003 |
| Robust (target) | 3.614 | 0.104 | 1.511 | 0.000 |

**MiniFab.** On all 252 blocks (Table A2), a recovery-aware policy using observed evidence reduces cost by 23.7% relative to the fixed graph and increases correct reuse by 15.4%. Independent inference is cheaper but recovers less. The hybrid policy recovers most, but 43.7% of its episodes still contain at least one incorrect reuse.

: Table A2. MiniFab, all 252 evaluation blocks. Hybrid uses a simulated 92%-accurate targeted channel.

| Policy | Cost | $N^{\mathrm{IR}}$ | $N^{\mathrm{CR}}$ | Tests |
|---|---|---|---|---|
| Fixed | 36.175 | 1.341 | 4.992 | 8.000 |
| Independent | 25.246 | 0.734 | 3.421 | 0.000 |
| Recovery-aware (observed) | 27.600 | 1.321 | 5.762 | 2.504 |
| Hybrid two-step | 33.301 | 0.627 | 8.476 | 11.405 |

## Data availability

The CNC datasets are publicly available at https://doi.org/10.5281/zenodo.10853254 and https://doi.org/10.5281/zenodo.15735480. The MiniFab output archive is available at https://github.com/ivanksinggih/Intel_minifab_Anylogic/tree/data. Code, stored line scenarios, processed CNC features and experiment outputs are available at [[TO COMPLETE A4: Zenodo DOI; withheld from the anonymized version if required]]. Redistribution of third-party data follows the original licences.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

[[TO COMPLETE A5: state the tool(s) used, for what purpose (e.g., language editing, restructuring, figure scripting), and that the authors reviewed and edited the content and take full responsibility for it. Both Elsevier and Taylor & Francis require this disclosure.]]

## References

Altman, E. (1999). *Constrained Markov decision processes*. Chapman & Hall/CRC. https://doi.org/10.1201/9781315140223

Angelopoulos, A. N., Bates, S., Candès, E. J., Jordan, M. I., & Lei, L. (2025). Learn then test: Calibrating predictive algorithms to achieve risk control. *The Annals of Applied Statistics, 19*(2), 1641–1662. https://doi.org/10.1214/24-AOAS1998

Argote, L., Beckman, S. L., & Epple, D. (1990). The persistence and transfer of learning in industrial settings. *Management Science, 36*(2), 140–154. https://doi.org/10.1287/mnsc.36.2.140

Argote, L., & Ingram, P. (2000). Knowledge transfer: A basis for competitive advantage in firms. *Organizational Behavior and Human Decision Processes, 82*(1), 150–169. https://doi.org/10.1006/obhd.2000.2893

Bates, S., Angelopoulos, A., Lei, L., Malik, J., & Jordan, M. (2021). Distribution-free, risk-controlling prediction sets. *Journal of the ACM, 68*(6), 1–34. https://doi.org/10.1145/3478535

Buchgeher, G., Gabauer, D., Martinez-Gil, J., & Ehrlinger, L. (2021). Knowledge graphs in manufacturing and production: A systematic literature review. *IEEE Access, 9*, 55537–55554. https://doi.org/10.1109/ACCESS.2021.3070395

Cai, B., Huang, L., & Xie, M. (2017). Bayesian networks in fault diagnosis. *IEEE Transactions on Industrial Informatics, 13*(5), 2227–2240. https://doi.org/10.1109/TII.2017.2695583

Chaloner, K., & Verdinelli, I. (1995). Bayesian experimental design: A review. *Statistical Science, 10*(3), 273–304. https://doi.org/10.1214/ss/1177009939

Chow, C. (1970). On optimum recognition error and reject tradeoff. *IEEE Transactions on Information Theory, 16*(1), 41–46. https://doi.org/10.1109/TIT.1970.1054406

Doltsinis, S., Ferreira, P., & Lohse, N. (2014). An MDP model-based reinforcement learning approach for production station ramp-up optimization: Q-learning analysis. *IEEE Transactions on Systems, Man, and Cybernetics: Systems, 44*(9), 1125–1138. https://doi.org/10.1109/TSMC.2013.2294155

Ferdows, K. (2006). Transfer of changing production know-how. *Production and Operations Management, 15*(1), 1–9. https://doi.org/10.1111/j.1937-5956.2006.tb00031.x

Frazier, P. I., Powell, W. B., & Dayanik, S. (2008). A knowledge-gradient policy for sequential information collection. *SIAM Journal on Control and Optimization, 47*(5), 2410–2439. https://doi.org/10.1137/070693424

Frazier, P. I., Powell, W. B., & Dayanik, S. (2009). The knowledge-gradient policy for correlated normal beliefs. *INFORMS Journal on Computing, 21*(4), 599–613. https://doi.org/10.1287/ijoc.1080.0314

Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. *ACM Computing Surveys, 46*(4), 1–37. https://doi.org/10.1145/2523813

Glock, C. H., & Grosse, E. H. (2015). Decision support models for production ramp-up: A systematic literature review. *International Journal of Production Research, 53*(21), 6637–6651. https://doi.org/10.1080/00207543.2015.1064185

Heckerman, D., Breese, J. S., & Rommelse, K. (1995). Decision-theoretic troubleshooting. *Communications of the ACM, 38*(3), 49–57. https://doi.org/10.1145/203330.203341

Hogan, A., Blomqvist, E., Cochez, M., d'Amato, C., de Melo, G., Gutierrez, C., Kirrane, S., Labra Gayo, J. E., Navigli, R., Neumaier, S., Ngonga Ngomo, A.-C., Polleres, A., Rashid, S. M., Rula, A., Schmelzeisen, L., Sequeda, J., Staab, S., & Zimmermann, A. (2022). Knowledge graphs. *ACM Computing Surveys, 54*(4), 1–37. https://doi.org/10.1145/3447772

Howard, R. A. (1966). Information value theory. *IEEE Transactions on Systems Science and Cybernetics, 2*(1), 22–26. https://doi.org/10.1109/TSSC.1966.300074

Iyengar, G. N. (2005). Robust dynamic programming. *Mathematics of Operations Research, 30*(2), 257–280. https://doi.org/10.1287/moor.1040.0129

Kaelbling, L. P., Littman, M. L., & Cassandra, A. R. (1998). Planning and acting in partially observable stochastic domains. *Artificial Intelligence, 101*(1–2), 99–134. https://doi.org/10.1016/S0004-3702(98)00023-X

Koren, Y., Gu, X., & Guo, W. (2018). Reconfigurable manufacturing systems: Principles, design, and future trends. *Frontiers of Mechanical Engineering, 13*(2), 121–136. https://doi.org/10.1007/s11465-018-0483-0

Koren, Y., Heisel, U., Jovane, F., Moriwaki, T., Pritschow, G., Ulsoy, G., & Van Brussel, H. (1999). Reconfigurable manufacturing systems. *CIRP Annals, 48*(2), 527–540. https://doi.org/10.1016/S0007-8506(07)63232-6

Koren, Y., & Shpitalni, M. (2010). Design of reconfigurable manufacturing systems. *Journal of Manufacturing Systems, 29*(4), 130–141. https://doi.org/10.1016/j.jmsy.2011.01.001

Krause, A., & Guestrin, C. (2009). Optimal value of information in graphical models. *Journal of Artificial Intelligence Research, 35*, 557–591. https://doi.org/10.1613/jair.2737

Lang, M., Deflorin, P., Dietl, H., & Lucas, E. (2014). The impact of complexity on knowledge transfer in manufacturing networks. *Production and Operations Management, 23*(11), 1886–1898. https://doi.org/10.1111/poms.12193

Langseth, H., & Portinale, L. (2007). Bayesian networks in reliability. *Reliability Engineering & System Safety, 92*(1), 92–108. https://doi.org/10.1016/j.ress.2005.11.037

Lu, J., Liu, A., Dong, F., Gu, F., Gama, J., & Zhang, G. (2019). Learning under concept drift: A review. *IEEE Transactions on Knowledge and Data Engineering, 31*(12), 2346–2363. https://doi.org/10.1109/TKDE.2018.2876857

Martinez, M., Schmitt, A.-M., Schiffler, A., & Engelmann, B. (2025). Production data set for five-axis CNC milling with multiple changeovers. *Scientific Data, 12*, [[TO COMPLETE A6: article number]]. https://doi.org/10.1038/s41597-025-05294-0

McDonald, C. J. (1997). Copy EXACTLY! A paradigm shift in technology transfer method. In *1997 IEEE/SEMI Advanced Semiconductor Manufacturing Conference and Workshop* (pp. 414–417). IEEE. https://doi.org/10.1109/ASMC.1997.630771

Memarzadeh, M., & Pozzi, M. (2016). Value of information in sequential decision making: Component inspection, permanent monitoring and system-level scheduling. *Reliability Engineering & System Safety, 154*, 137–151. https://doi.org/10.1016/j.ress.2016.05.014

Nilim, A., & El Ghaoui, L. (2005). Robust control of Markov decision processes with uncertain transition matrices. *Operations Research, 53*(5), 780–798. https://doi.org/10.1287/opre.1050.0216

Pan, S. J., & Yang, Q. (2010). A survey on transfer learning. *IEEE Transactions on Knowledge and Data Engineering, 22*(10), 1345–1359. https://doi.org/10.1109/TKDE.2009.191

Papakonstantinou, K. G., & Shinozuka, M. (2014). Planning structural inspection and maintenance policies via dynamic programming and Markov processes. Part I: Theory. *Reliability Engineering & System Safety, 130*, 202–213. https://doi.org/10.1016/j.ress.2014.04.005

Pearl, J., & Bareinboim, E. (2014). External validity: From do-calculus to transportability across populations. *Statistical Science, 29*(4), 579–595. https://doi.org/10.1214/14-STS486

Powell, W. B., & Ryzhov, I. O. (2012). *Optimal learning*. Wiley. https://doi.org/10.1002/9781118309858

Præst Knudsen, M., & Madsen, E. S. (2014). The managerial issues related to transferring shop floor knowledge in manufacturing relocation. *International Journal of Operations & Production Management, 34*(11), 1389–1416. https://doi.org/10.1108/IJOPM-01-2013-0044

Quiñonero-Candela, J., Sugiyama, M., Schwaighofer, A., & Lawrence, N. D. (Eds.). (2009). *Dataset shift in machine learning*. MIT Press. https://doi.org/10.7551/mitpress/9780262170055.001.0001

Rainforth, T., Foster, A., Ivanova, D. R., & Bickford Smith, F. (2024). Modern Bayesian experimental design. *Statistical Science, 39*(1), 100–114. https://doi.org/10.1214/23-STS915

Ramírez-Hernández, J. A., & Fernandez, E. (2009). A simulation-based approximate dynamic programming approach for the control of the Intel Mini-Fab benchmark model. In *Proceedings of the 2009 Winter Simulation Conference* (pp. 1634–1645). IEEE. https://doi.org/10.1109/WSC.2009.5429179

Sapel, P., Molinas Comet, L., Dimitriadis, I., Hopmann, C., & Decker, S. (2025). A review and classification of manufacturing ontologies. *Journal of Intelligent Manufacturing, 36*(6), 3669–3693. https://doi.org/10.1007/s10845-024-02425-z

Schmitt, A.-M., & Engelmann, B. (2024). A series production data set for five-axis CNC milling. *Data, 9*(5), 66. https://doi.org/10.3390/data9050066

Shimodaira, H. (2000). Improving predictive inference under covariate shift by weighting the log-likelihood function. *Journal of Statistical Planning and Inference, 90*(2), 227–244. https://doi.org/10.1016/S0378-3758(00)00115-4

Singgih, I. K. (2021). Production flow analysis in a semiconductor fab using machine learning techniques. *Processes, 9*(3), 407. https://doi.org/10.3390/pr9030407

Surbier, L., Alpan, G., & Blanco, E. (2014). A comparative study on production ramp-up: State-of-the-art and new challenges. *Production Planning & Control, 25*(15), 1264–1286. https://doi.org/10.1080/09537287.2013.817624

Szulanski, G. (1996). Exploring internal stickiness: Impediments to the transfer of best practice within the firm. *Strategic Management Journal, 17*(S2), 27–43. https://doi.org/10.1002/smj.4250171105

Tercan, H., & Meisen, T. (2022). Machine learning and deep learning based predictive quality in manufacturing: A systematic review. *Journal of Intelligent Manufacturing, 33*(7), 1879–1905. https://doi.org/10.1007/s10845-022-01963-8

Terwiesch, C., & Bohn, R. E. (2001). Learning and process improvement during production ramp-up. *International Journal of Production Economics, 70*(1), 1–19. https://doi.org/10.1016/S0925-5273(00)00045-1

Terwiesch, C., & Xu, Y. (2004). The copy-exactly ramp-up strategy: Trading-off learning with process change. *IEEE Transactions on Engineering Management, 51*(1), 70–84. https://doi.org/10.1109/TEM.2003.822465

Tyre, M. J., & von Hippel, E. (1997). The situated nature of adaptive learning in organizations. *Organization Science, 8*(1), 71–83. https://doi.org/10.1287/orsc.8.1.71

von Hippel, E. (1994). "Sticky information" and the locus of problem solving: Implications for innovation. *Management Science, 40*(4), 429–439. https://doi.org/10.1287/mnsc.40.4.429

Wan, Y., Liu, Y., Chen, Z., Chen, C., Li, X., Hu, F., & Packianather, M. (2024). Making knowledge graphs work for smart manufacturing: Research topics, applications and prospects. *Journal of Manufacturing Systems, 76*, 103–132. https://doi.org/10.1016/j.jmsy.2024.07.009

Wiesemann, W., Kuhn, D., & Rustem, B. (2013). Robust Markov decision processes. *Mathematics of Operations Research, 38*(1), 153–183. https://doi.org/10.1287/moor.1120.0566

Zhang, W., Deng, L., Zhang, L., & Wu, D. (2023). A survey on negative transfer. *IEEE/CAA Journal of Automatica Sinica, 10*(2), 305–329. https://doi.org/10.1109/JAS.2022.106004
