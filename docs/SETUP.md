# Workshop setup

Join us on **Friday 4 December 2026, 14:00–15:30, on Zoom** for help setting up the tools needed for the workshop. The session is open to everyone registered for the main workshop; the Zoom link will be provided to registered participants.

We will use **GitHub Codespaces** as the workshop computing environment, and a coding agent in VS Code on your laptop for part of the workshop. The setup session is an opportunity to get both working and ask for help.

Here is how the three GitHub repositories, your Codespace and your laptop are related:

```text
 GitHub
 +---------------------------+              +--------------------------------+
 | datngu/workshop-template  |   ------>    | <your_account>/responsible-ai  |
 | Workshop template         | use template | Your repository                |
 +---------------------------+              +--------------------------------+
                                                    |
                                              create Codespace
                                                    v
 +--------------------------------------+   +----------------------------------+
 | ofrei-lab/                           |   | Your Codespace                   |
 | OBiWoW-2026-responsible-ai           |   |                                  |
 | Organizers' materials                |   | responsible-ai/                 |
 +--------------------------------------+   |   Your working files             |
                     |                      |   OBiWoW-2026-responsible-ai/    |
                     +--- cloned during --->|     Separate materials clone     |
                          Codespace setup   +----------------------------------+

 Your laptop
 +----------------------------------------------+
 | responsible-ai/                              |
 | Local clone of <your_account>/responsible-ai |
 +----------------------------------------------+
      Clone, push and pull with your GitHub repository
```

Your work belongs in `responsible-ai/`, outside the materials folder. The materials clone is ignored by your repository's Git so it is not included in your commits.


## Prerequisites

- Arrange access to a coding agent. UiO staff and students can request a personal GPT UiO API key in advance using the [UiO instructions](https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/bestilling-av-tilgang-til-gpt-uio-api.html). See [Choose a coding agent and model](#choose-a-coding-agent-and-model) for our recommendations and alternatives.

## Suggestion for choosing a coding agent and model

This instructions for choosing a coding agent and model are relevant if you're configuring coding agent on your laptop or in github codespace (see steps below).

1. **Use your favourite coding agent and model** if you already have a working setup.
2. **Otherwise, we suggest Cline with a GPT UiO API key.** Select the OpenAI Compatible provider and use:

   ```text
   base URL: https://gpt.uio.no/api/v1
   model ID: gpt-5.4
   ```

   Enter your personal GPT UiO API key. See [UiO's API setup guidance](https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/api-nokler-gjennom-gpt-uio.html) for configuration help and [UiO's model overview](https://www.uio.no/english/services/it/ai/gpt-uio/help/model-overview.html) for availability.
3. **If you do not have a GPT UiO API key, try Cline with a free model.** Create a Cline account, sign in from the extension, and select the Cline provider (shown as **Cline (usage-billing)** in some versions). Look for **NVIDIA Nemotron 3.5 Super VL (120B)** and select it if it is marked `FREE`. If it is unavailable, choose another model marked `FREE` or ask a facilitator for help. Free models and usage limits can change; see [Cline's free model guidance](https://docs.cline.bot/getting-started/free-models). Free promotions may also appear under the ClinePass provider; a paid ClinePass subscription is not required to use free promotions.

You can also use a coding agent available through your institution or another account you already have, subject to your institution's guidance. Another free option is [GitHub Copilot Free](https://github.com/features/copilot/plans): activate it on your GitHub account and install the GitHub Copilot extension in VS Code. It provides limited chat and agent usage; its interface differs from Cline, and the template does not currently preinstall the Copilot extension.

### Recommended settings

For Cline, we suggest:

```text
reasoning effort: medium (if available for your chosen model)
auto-approve: read, edit, execute, fetch web content, use MCP
```

## Set up your Codespaces environment

- Create a [GitHub account](https://github.com/) if you do not already have one.
- Follow the [workshop template instructions](https://github.com/datngu/workshop-template) to create **your own repository** from the template. Select your GitHub account as the owner and name the repository `responsible-ai`. Its address will be `https://github.com/<your_github_account>/responsible-ai` (replace `<your_github_account>` with your username). Create a Codespace for your repository and check that its tools work. The template guide also explains how to configure Cline in the Codespace.
- To check basic Python and R functionality, open a terminal in the Codespace at the root of your own repository and run:
    ```sh
    python OBiWoW-2026-responsible-ai/scripts/check_python.py
    Rscript OBiWoW-2026-responsible-ai/scripts/check_r.R
    ```
  Both scripts should print a success message; ask the organizers for help if either fails.

## Set up your local environment

- Install [Visual Studio Code (VS Code)](https://code.visualstudio.com/) on your laptop.

- Install Cline, or the extension for your chosen coding agent, in **VS Code on your laptop**, and configure it using the [model and settings guidance above](#choose-a-coding-agent-and-model). Test it with a short question. Setting up the extension in a Codespace does not necessarily configure the extension on your laptop, so check both. Keep API keys private; do not share them or commit them to Git.

- On macOS or Linux, install [Git](https://git-scm.com/) if needed; on Windows, install [GitHub Desktop](https://desktop.github.com/). Configure it to access your GitHub account, clone your own `<your_github_account>/responsible-ai` repository to your laptop, and check that you can commit and push a small change. Ask for help during the setup session if needed.

## Checklist after the setup session

- [ ] I have a GitHub account.
- [ ] I have created my own `<your_github_account>/responsible-ai` repository from the [workshop template](https://github.com/datngu/workshop-template).
- [ ] I have created a Codespace for that repository and checked its environment as described in the template instructions.
- [ ] I have run both the Python and R check scripts in the Codespace and seen their success messages.
- [ ] I have a GPT UiO API key **or** another working coding-agent option, including a free option if appropriate.
- [ ] I have VS Code on my laptop, with Cline configured and tested with GPT UiO **or** my chosen alternative coding agent configured and tested locally.
- [ ] Git or GitHub Desktop on my laptop is configured to access my GitHub account; I have cloned my repository and tested a commit and push.
- [ ] I have selected a model and checked the reasoning and auto-approval settings as described above.
- [ ] I can use my chosen coding agent in the Codespace as well, or have asked the organizers for help with an alternative.
- [ ] After testing, I stopped my Codespace as explained in the template guide so it does not continue using my free quota.
