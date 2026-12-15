# The GAN Objective and Distribution Matching

GAN loss looks like a classifier loss, but underneath it is actually distribution matching via Jensen–Shannon divergence. Start with the original GAN objective:
``` math
\min_G \max_D V(D,G) = \mathbb{E}_{x \sim p_{\text{data}}} [\log D(x)] + \mathbb{E}_{x \sim p_g} [\log (1 - D(x))]
```
Key terms:

- $`p_{\text{data}}`$: The real-data distribution.

- $`p_g`$: The distribution produced by the generator $`G`$.

- $`D(x)`$: The probability that $`x`$ comes from the real data rather than the generated distribution.

# First, freeze the Generator

Suppose $`p_g`$ is fixed. We ask: What is the best possible discriminator $`D^*(x)`$?

For each particular $`x`$, maximize:
``` math
p_{\text{data}}(x)\log D(x) + p_g(x)\log(1-D(x))
```
Taking the derivative with respect to $`D(x)`$:
``` math
\frac{p_{\text{data}}(x)}{D(x)} - \frac{p_g(x)}{1-D(x)} = 0
```
Solving for $`D(x)`$:
``` math
\boxed{ D^*(x)= \frac{p_{\text{data}}(x)} {p_{\text{data}}(x)+p_g(x)} }
```
This is the key equation. The optimal discriminator is literally comparing the two distributions.

- If real density is high ($`p_{\text{data}}(x) \gg p_g(x)`$), then $`D^*(x) \approx 1`$.

- If generated density is high ($`p_g(x) \gg p_{\text{data}}(x)`$), then $`D^*(x) \approx 0`$.

# Now plug $`D^*`$ back into the GAN objective

We get:
``` math
V(D^*,G) = \mathbb{E}_{x \sim p_{\text{data}}} \left[ \log \frac{p_{\text{data}}(x)}{p_{\text{data}}(x)+p_g(x)} \right] + \mathbb{E}_{x \sim p_g} \left[ \log \frac{p_g(x)}{p_{\text{data}}(x)+p_g(x)} \right]
```
Define the mixture distribution:
``` math
m(x)=\frac{p_{\text{data}}(x)+p_g(x)}{2}
```
Which means:
``` math
p_{\text{data}}(x)+p_g(x)=2m(x)
```
Substituting this back gives:
``` math
\log \frac{p_{\text{data}}(x)}{p_{\text{data}}(x)+p_g(x)} = \log\frac{p_{\text{data}}(x)}{m(x)}-\log 2
```
(Similarly for $`p_g`$). Therefore:
``` math
V(D^*,G) = KL(p_{\text{data}}\|m) + KL(p_g\|m) - 2\log 2
```
Since the Jensen–Shannon divergence is defined as:
``` math
JS(P\|Q) = \frac{1}{2} KL(P\|M) + \frac{1}{2} KL(Q\|M) \quad \text{where } M=\frac{P+Q}{2}
```
We can rewrite the objective as:
``` math
\boxed{ V(D^*,G) = 2JS(p_{\text{data}}\|p_g)-2\log 2 }
```
That’s the connection. The GAN is effectively trying to minimize the divergence:
``` math
\boxed{JS(p_{\text{data}}\|p_g)}
```
because the other term, $`-2\log 2`$, is just a constant. So the ultimate goal becomes:
``` math
\boxed{ G:\quad p_g \rightarrow p_{\text{data}} }
```
The generator isn’t directly comparing individual images. It’s trying to make its entire generated distribution look like the real-data distribution.

# The beautiful endpoint

If the generator becomes perfect ($`p_g = p_{\text{data}}`$), then:
``` math
JS(p_{\text{data}}\|p_g)=0 \implies V(D^*,G)=-2\log 2
```
At this point, the discriminator outputs:
``` math
D^*(x) = \frac{p_{\text{data}}(x)}{p_{\text{data}}(x)+p_g(x)} = \frac{1}{2}
```
So the discriminator says:
``` math
\boxed{D(x)=0.5}
```
for everything. It can’t tell real from fake anymore.

# The Conceptual Chain

``` math
\boxed{ \text{BCE loss} \rightarrow \text{optimal discriminator } D^*(x)=\frac{p_{\text{data}}}{p_{\text{data}}+p_g} \rightarrow JS(p_{\text{data}}\|p_g) }
```
And this is why GANs are fundamentally generative distribution-matching models, rather than merely “a generator fooling a classifier”.

One important wrinkle: The original minimax generator loss and the commonly used non-saturating generator loss are not mathematically identical, even though they have the same desired equilibrium. That’s where the practical GAN loss gets interesting.

------------------------------------------------------------------------

# Support in KL Divergence

Support is one of those terms that sounds more complicated than it is. For KL divergence:
``` math
\boxed{ KL(P\|Q) = \int P(x)\log\frac{P(x)}{Q(x)}dx }
```
The support of $`P`$ means:
``` math
\boxed{\operatorname{supp}(P)=\{x:P(x)>0\}}
```
In plain English: all the $`x`$’s where $`P`$ actually has probability mass/density. For example, suppose:
``` math
P(x)=0.2,\ 0.5,\ 0.3
```
over three possible values $`x=\{1,2,3\}`$. Then the support is:
``` math
\{1,2,3\}
```
because $`P(x)>0`$ for all three. But if $`P=(0.2,0.8,0)`$, then $`\operatorname{supp}(P)=\{1,2\}`$ because $`P(3)=0`$.

## Why does support matter for KL?

Look at the discrete form:
``` math
KL(P\|Q)=\sum_x P(x)\log\frac{P(x)}{Q(x)}
```
Suppose $`P(x)>0`$ but $`Q(x)=0`$. Then:
``` math
\frac{P(x)}{Q(x)}=\infty
```
and therefore:
``` math
\boxed{KL(P\|Q)=\infty}
```
So for KL to be finite, we need:
``` math
\boxed{\operatorname{supp}(P)\subseteq\operatorname{supp}(Q)}
```
That’s the vital condition.

# The GAN Connection

This connects directly to what we were doing with GANs. For $`KL(p_{\text{data}}\|m)`$ where $`m=\frac{p_{\text{data}}+p_g}{2}`$, notice something nice: Whenever $`p_{\text{data}}(x)>0`$, we automatically have $`m(x)>0`$ because:
``` math
m(x)=\frac{p_{\text{data}}(x)+p_g(x)}{2}
```
Therefore:
``` math
\operatorname{supp}(p_{\text{data}}) \subseteq \operatorname{supp}(m)
```
Likewise:
``` math
\operatorname{supp}(p_g) \subseteq \operatorname{supp}(m)
```
That’s the exact reason the Jensen–Shannon divergence is well-behaved here, whereas ordinary KL between $`p_{\text{data}}`$ and $`p_g`$ completely blows up to infinity when their supports do not overlap.

## Tiny Mental Picture

- **Support = where the distribution lives**

- $`KL(P\|Q)`$ **asks: does $`Q`$ cover everywhere $`P`$ lives?**

------------------------------------------------------------------------

# Gaussian Mixture Models (GMM)

A Gaussian Mixture Model (GMM) is simply a mixture where each component $`p_k(x)`$ is a Gaussian:
``` math
\boxed{ p(x)=\sum_{k=1}^{K}\pi_k\mathcal{N}(x;\mu_k,\Sigma_k) }
```
For example, a mixture of 3 Gaussians:
``` math
p(x)= 0.2\,\mathcal{N}(x;\mu_1,\Sigma_1) + 0.5\,\mathcal{N}(x;\mu_2,\Sigma_2) + 0.3\,\mathcal{N}(x;\mu_3,\Sigma_3)
```
The $`\pi_k`$’s dictate how much each Gaussian contributes.

- **Mixture distribution** $`\rightarrow`$ general probabilistic concept.

- **Mixture of Gaussians / GMM** $`\rightarrow`$ components happen to be Gaussian.

- **GAN’s** $`m(x)`$ $`\rightarrow`$ also a mixture, but its components are $`p_{\text{data}}`$ and $`p_g`$, not necessarily Gaussians:
  ``` math
  m(x)=\frac{1}{2}p_{\text{data}}(x)+\frac{1}{2}p_g(x)
  ```

So don’t automatically associate mixture = Gaussian. Gaussian is just one possible type of component.

## Why call it a mixture if we’re summing the components?

The distinction is subtle. Yes, mathematically we sum them:
``` math
p(x)=\sum_k \pi_k p_k(x)
```
But it’s a weighted sum, not just an arbitrary sum. The weights satisfy:
``` math
\pi_k\ge 0,\qquad \sum_k\pi_k=1
```
That’s what makes the result a valid probability distribution. For two components:
``` math
p(x)=0.4p_1(x)+0.6p_2(x)
```
You can interpret this process as:
``` math
\boxed{\text{choose }p_1\text{ with probability }0.4 \quad\text{or}\quad p_2\text{ with probability }0.6}
```
Then sample from the chosen distribution. “Mixture” is the probabilistic interpretation of the weighted sum.

Compare it to a plain sum like $`p_1(x)+p_2(x)`$. This generally isn’t a probability distribution, because its integral is $`1 + 1 = 2`$, not $`1`$. But $`\frac{1}{2}p_1(x)+\frac{1}{2}p_2(x)`$ integrates perfectly to $`1`$, making it a valid distribution. That’s why in our GAN derivation, $`m(x)`$ is a 50–50 mixture of the two distributions.

# Progressing to the Infinite Continuum

For a finite mixture:
``` math
p(x)=\sum_{k=1}^{K}\pi_k\mathcal{N}(x;\mu_k,\Sigma_k) \quad \text{with } \sum_{k=1}^K\pi_k=1
```
If you have infinitely many Gaussian components, the discrete sum naturally transforms into an integral:
``` math
\boxed{ p(x)=\int \mathcal{N}(x;\mu,\Sigma)\,d\Pi(\mu,\Sigma) }
```
where $`\Pi`$ acts as a mixing distribution over the Gaussian parameters. Or, if we are only varying the mean $`\mu`$:
``` math
\boxed{ p(x)=\int \mathcal{N}(x;\mu,\Sigma)\,p(\mu)\,d\mu }
```
Here, $`p(\mu)`$ tells us how much weight each possible Gaussian mean gets.

<div class="center">

| **One Gaussian** | $`\rightarrow`$ | **Finite Gaussian Mixture** | $`\rightarrow`$ | **Infinite Gaussian Mixture** |
|:--:|:--:|:--:|:--:|:--:|
| $`\mathcal{N}(x;\mu,\Sigma)`$ |  | $`\sum_k\pi_k\mathcal{N}(x;\mu_k,\Sigma_k)`$ |  | $`\int \mathcal{N}(x;\mu,\Sigma)p(\mu)\,d\mu`$ |

</div>

The crucial intuition: an infinite Gaussian mixture can represent extremely complicated distributions. You are effectively placing Gaussian “bumps” everywhere and weighting them continuously. This is exactly why mixture models are called universal density approximators.

# VAEs as Continuous Mixture Models

A VAE (Variational Autoencoder) approaches this by saying: Instead of directly learning a complicated distribution over $`x`$, introduce a latent variable $`z`$, learn a distribution over $`z`$, and generate $`x`$ from $`z`$.

The generative story is:
``` math
\boxed{ z\sim p(z),\qquad x\sim p_\theta(x|z) }
```
Usually, $`p(z)=\mathcal{N}(0,I)`$ and the decoder defines $`p_\theta(x|z)`$. We want to compute the marginal likelihood:
``` math
p_\theta(x) = \int p_\theta(x|z)p(z)\,dz
```
Notice the integral! This is explicitly an infinite mixture:
``` math
\boxed{ p_\theta(x) = \int p_\theta(x|z)\,p(z)\,dz }
```
Every possible latent vector $`z`$ provides a component $`p_\theta(x|z)`$. If the decoder maps to a Gaussian distribution:
``` math
p_\theta(x|z) = \mathcal{N}(x;\mu_\theta(z),\Sigma_\theta(z))
```
Then:
``` math
\boxed{ p_\theta(x) = \int \mathcal{N}(x;\mu_\theta(z),\Sigma_\theta(z)) p(z)\,dz }
```
That is literally a continuous/infinite mixture of Gaussians.

# The Variational Lower Bound (ELBO)

Because computing that marginal integral directly is intractable, the VAE introduces an encoder $`q_\phi(z|x)`$ to approximate the true posterior $`p_\theta(z|x)`$. We then maximize the ELBO (Evidence Lower Bound):
``` math
\boxed{ \log p_\theta(x) \ge \mathbb{E}_{q_\phi(z|x)} [\log p_\theta(x|z)] - KL(q_\phi(z|x)\|p(z)) }
```
Breaking down the two familiar terms:

- $`\mathbb{E}_{q(z|x)}[\log p(x|z)]`$: The reconstruction term.

- $`-KL(q(z|x)\|p(z))`$: The regularisation term (forcing the latent distribution close to the prior).

If the decoder assumes a Gaussian distribution with a fixed identity variance, maximizing that reconstruction log-likelihood mathematically corresponds directly to a squared error (MSE) loss.

------------------------------------------------------------------------

# Importance Sampling

Importance sampling is basically the trick we use when an expectation under one distribution is hard to compute, but we can sample from another easier distribution.

Suppose we want:
``` math
\mathbb{E}_{p(z)}[f(z)] = \int f(z)p(z)\,dz
```
but sampling from $`p(z)`$ or evaluating the integral is inconvenient.

Choose another distribution $`q(z)`$ that we *can* sample from. Multiply and divide by $`q(z)`$:
``` math
\int f(z)p(z)\,dz = \int f(z)p(z)\frac{q(z)}{q(z)}\,dz
```
Therefore:
``` math
\mathbb{E}_p[f(z)] = \mathbb{E}_q\left[f(z)\frac{p(z)}{q(z)}\right]
```
Now sample $`z_1, \dots, z_N \sim q(z)`$ and estimate:
``` math
\mathbb{E}_p[f(z)] \approx \frac{1}{N}\sum_{i=1}^N f(z_i)\frac{p(z_i)}{q(z_i)}
```
The ratio $`w(z) = \frac{p(z)}{q(z)}`$ is the **importance weight**.

## Why the name?

Suppose $`p(z)`$ says a region is very important, but $`q(z)`$ doesn’t sample that region very often. Then:
``` math
\frac{p(z)}{q(z)}
```
becomes large, so samples from that region get *more importance*.

Conversely, if $`q(z)`$ samples somewhere too often:
``` math
p(z) < q(z)
```
the weight is small.

# Connecting Importance Sampling to the VAE

Remember the marginal likelihood:
``` math
p_\theta(x) = \int p_\theta(x|z)p(z)\,dz
```
This is difficult to calculate. We can use the encoder distribution $`q_\phi(z|x)`$ as our sampling distribution.

Multiply and divide by $`q_\phi(z|x)`$:
``` math
p_\theta(x) = \int p_\theta(x|z)p(z)\frac{q_\phi(z|x)}{q_\phi(z|x)}\,dz
```
Therefore:
``` math
p_\theta(x) = \mathbb{E}_{q_\phi(z|x)}\left[\frac{p_\theta(x|z)p(z)}{q_\phi(z|x)}\right]
```
Now sample $`z_i \sim q_\phi(z|x)`$ and estimate:
``` math
p_\theta(x) \approx \frac{1}{N}\sum_i \frac{p_\theta(x|z_i)p(z_i)}{q_\phi(z_i|x)}
```
That’s **importance sampling for the VAE**.

# The Important Distinction: ELBO vs. Importance Sampling

And here’s the really important distinction:

The ELBO uses:
``` math
\mathbb{E}_q\left[\log\frac{p(x,z)}{q(z|x)}\right]
```
while importance sampling estimates:
``` math
\mathbb{E}_q\left[\frac{p(x,z)}{q(z|x)}\right]
```

The log is outside vs. inside—that’s the connection to **Jensen’s inequality**:
``` math
\log\mathbb{E}[X] \ge \mathbb{E}[\log X]
```
So:
``` math
\log p(x) = \log\mathbb{E}_q\left[\frac{p(x,z)}{q(z|x)}\right]
```
and Jensen gives:
``` math
\log p(x) \ge \mathbb{E}_q\left[\log\frac{p(x,z)}{q(z|x)}\right]
```
That right-hand side is exactly the **VAE ELBO**.

# The Big Picture

``` math
\boxed{ \text{VAE} = \text{latent variable model} + \text{variational inference} }
```
``` math
\boxed{ \text{VAE marginal } p(x) = \text{continuous mixture of decoder distributions} }
```
