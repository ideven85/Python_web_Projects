## Generative Adversarial Networks (GANs)

* **Minimax Objective Function:**

$$\min_G \max_D V(D, G) = \mathbb{E}_{x \sim p_{\text{data}}(x)} [ \log D(x) ] + \mathbb{E}_{z \sim p_z(z)} [ \log (1 - D(G(z))) ]$$


* **Non-Saturating Generator Loss:**

$$\min_G \mathbb{E}_{z \sim p_z(z)} [ -\log D(G(z)) ]$$


* **Optimal Discriminator and JS Divergence Connection:**
* $D^*(x) = \frac{p_{\text{data}}(x)}{p_{\text{data}}(x) + p_G(x)}$
* $V(D^*, G) = -\log 4 + 2 \cdot \text{JSD}(p_{\text{data}} \parallel p_G)$


* **Wasserstein GAN (WGAN) Objective:**

$$\min_G \max_{D \in \mathcal{L}_1} \mathbb{E}_{x \sim p_{\text{data}}(x)} [ D(x) ] - \mathbb{E}_{z \sim p_z(z)} [ D(G(z)) ]$$



---

## Variational Autoencoders (VAEs)

* **The Evidence Lower Bound (ELBO):**
* **Joint-Density View:**

$$\text{ELBO}(x; \theta, \phi) = \mathbb{E}_{q_\phi(z\vert{}x)} \left[ \log \frac{p_\theta(x, z)}{q_\phi(z\vert{}x)} \right]$$


* **Inference and KL Gap View:**

$$\log p_\theta(x) = \text{ELBO}(x; \theta, \phi) + D_{\text{KL}}( q_\phi(z\vert{}x) \parallel p_\theta(z\vert{}x) )$$


$$\text{ELBO}(x; \theta, \phi) = \log p_\theta(x) - D_{\text{KL}}( q_\phi(z\vert{}x) \parallel p_\theta(z\vert{}x) )$$


* **Training View (Reconstruction + Prior Regularization):**

$$\text{ELBO}(x; \theta, \phi) = \mathbb{E}_{q_\phi(z\vert{}x)} [ \log p_\theta(x\vert{}z) ] - D_{\text{KL}}( q_\phi(z\vert{}x) \parallel p(z) )$$




* **Gaussian Reparameterization Trick:**
* $z = \mu_\phi(x) + \sigma_\phi(x) \odot \epsilon$, where $\epsilon \sim \mathcal{N}(0, I)$



---

## Importance Sampling

* **Expectation and Monte Carlo Estimator:**

$$p_\theta(x) = \mathbb{E}_{z \sim q(z)} \left[ \frac{p_z(z)}{q(z)} p_\theta(x\vert{}z) \right]$$


$$\hat{p}_\theta(x) = \frac{1}{K} \sum_{k=1}^K \left[ \frac{p_z(z_k)}{q(z_k)} p_\theta(x\vert{}z_k) \right], \quad \text{where } z_k \sim q(z)$$



---

## Denoising Diffusion Probabilistic Models (DDPM)

* **Variational Lower Bound ($L_{\text{VLB}}$) Decomposition:**
* $L_{\text{VLB}} = \text{Prior Matching Term} + \text{Reverse Denoising Steps} - \text{Reconstruction Loss}$
* $$L_{\text{VLB}} = D_{\text{KL}}( q(x_T\vert{}x_0) \parallel p(x_T) ) + \sum_{t=2}^T D_{\text{KL}}( q(x_{t-1}\vert{}x_t, x_0) \parallel p_\theta(x_{t-1}\vert{}x_t) ) - \log p_\theta(x_0\vert{}x_1)$$





---

> If you would like to go through any of these derivations step-by-step or walk through code implementations for them, just let me know!

Here is a PyTorch implementation of the **GAN minimax game** [1, 2], demonstrating both the theoretical minimax objective and the practical non-saturating generator objective [3].

---

### PyTorch Implementation

```python
import torch
import torch.nn as nn
import torch.optim as optim

# 1. Define Model Architectures
class Generator(nn.Module):
    def __init__(self, latent_dim, data_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(latent_dim, 128),
            nn.ReLU(),
            nn.Linear(128, data_dim)
        )
    def forward(self, z):
        return self.net(z)

class Discriminator(nn.Module):
    def __init__(self, data_dim):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(data_dim, 128),
            nn.LeakyReLU(0.2),
            nn.Linear(128, 1),
            nn.Sigmoid()  # Outputs probability D(x) in [4]
        )
    def forward(self, x):
        return self.net(x)

# Initialize models, loss, and optimizers
latent_dim, data_dim = 100, 784
G = Generator(latent_dim, data_dim)
D = Discriminator(data_dim)

criterion = nn.BCELoss()  # Binary Cross-Entropy Loss
optimizer_D = optim.Adam(D.parameters(), lr=2e-4)
optimizer_G = optim.Adam(G.parameters(), lr=2e-4)

# 2. Training Loop
def train_step(real_data, batch_size):
    # Labels for classification
    real_labels = torch.ones(batch_size, 1)   # Label = 1 for real
    fake_labels = torch.zeros(batch_size, 1)  # Label = 0 for fake
    
    # ----------------------------------------------------
    # Step 1: Optimize Discriminator (Maximize V(D, G))
    # ----------------------------------------------------
    optimizer_D.zero_grad()
    
    # Loss on real samples: E_x [log D(x)]
    d_real_preds = D(real_data)
    loss_d_real = criterion(d_real_preds, real_labels)
    
    # Sample noise z ~ N(0, I) and generate fake data G(z)
    z = torch.randn(batch_size, latent_dim)
    fake_data = G(z)
    
    # Loss on fake samples: E_z [log(1 - D(G(z)))]
    d_fake_preds = D(fake_data.detach())  # Detach G to avoid updating G weights
    loss_d_fake = criterion(d_fake_preds, fake_labels)
    
    # Total Discriminator Loss (Minimizing BCE is equivalent to Maximizing V(D, G))
    loss_D = loss_d_real + loss_d_fake
    loss_D.backward()
    optimizer_D.step()
    
    # ----------------------------------------------------
    # Step 2: Optimize Generator (Minimize V(D, G))
    # ----------------------------------------------------
    optimizer_G.zero_grad()
    
    # Pass fake data through Discriminator again
    d_fake_preds_for_g = D(fake_data)
    
    # NON-SATURATING LOSS (Recommended in practice):
    # Instead of min log(1 - D(G(z))), maximize log D(G(z)) using real_labels (1)
    loss_G = criterion(d_fake_preds_for_g, real_labels)
    
    loss_G.backward()
    optimizer_G.step()
    
    return loss_D.item(), loss_G.item()
```

---

### The Marginal Distribution as a Mixture

In a standard Variational Autoencoder, the marginal distribution of the data $p_\theta(x)$ is defined by marginalizing out the latent variables $z$:

$$p_\theta(x) = \int p_\theta(x\vert{}z) p(z) \, dz$$

Because $z$ is a continuous latent space and the prior $p(z) = \mathcal{N}(0, I)$ is typically a standard normal distribution, this integral represents an **infinite mixture of Gaussians**.

---

### Key Components of the Mixture

* **The Latent Prior ($p(z)$):** Acts as the continuous mixing distribution, determining how probability mass is distributed across the latent space.
* **The Decoder ($p_\theta(x\vert{}z)$):** Serves as the infinite set of component distributions. If we use a Gaussian decoder, every single point $z \in \mathbb{R}^d$ parameterizes a distinct Gaussian component (e.g., $\mathcal{N}(x; \mu_\theta(z), \sigma^2 I)$) in the data space.
* **The Infinite Sum:** Unlike a finite Gaussian Mixture Model (GMM) with $K$ discrete components, the VAE blends an uncountably infinite number of Gaussian components smoothly mapped by a deep neural network.

---

### Why This Perspective Matters

* **Parametric Sharing:** Instead of learning independent parameters for every component like a classical GMM, a VAE uses a neural network decoder to tie the parameters of nearby latent points together, allowing it to scale effectively to high-dimensional data like images.
* **Manifold Warping:** The non-linear decoder takes a simple, unimodal isotropic Gaussian prior and warps it to construct a complex, multimodal distribution capable of capturing intricate data topologies.

---

Would you like to explore how the reparameterization trick enables gradient-based optimization through this infinite mixture during training?