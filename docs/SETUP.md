# Workshop setup

Join us on **Friday 4 December 2026, 14:00–15:30, on Zoom** for help setting up the tools needed for the workshop. The session is open to everyone registered for the main workshop; the Zoom link will be provided to registered participants.

We will use **GitHub Codespaces** as the workshop computing environment, and a coding agent in VS Code on your laptop for part of the workshop. The setup session is an opportunity to get both working and ask for help.

Here is how the three GitHub repositories, your Codespace and your laptop are related:

```text
 GitHub
 +---------------------------+       +--------------------------------+
 | datngu/workshop-template  | ----> | <your_account>/responsible-ai  |
 | Workshop template         | create| Your repository                |
 +---------------------------+       +--------------------------------+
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

- Arrange access to a coding agent. UiO staff and students can request a personal GPT UiO API key in advance using the [UiO instructions](https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/bestilling-av-tilgang-til-gpt-uio-api.html). If you do not have one, see the alternatives below.

## Set up your Codespaces environment

- Create a [GitHub account](https://github.com/) if you do not already have one.
- Follow the [workshop template instructions](https://github.com/datngu/workshop-template) to create **your own repository** from the template. Select your GitHub account as the owner and name the repository `responsible-ai`. Its address will be `https://github.com/<your_github_account>/responsible-ai` (replace `<your_github_account>` with your username). If you already have a repository with that name, choose a different name and use it in the steps below. Create a Codespace for your repository and check that its tools work. The template guide also explains how to configure Cline in the Codespace.
- To check basic Python and R functionality, open a terminal in the Codespace at the root of your own repository and run:
    ```sh
    python OBiWoW-2026-responsible-ai/scripts/check_python.py
    Rscript OBiWoW-2026-responsible-ai/scripts/check_r.R
    ```
  Both scripts should print a success message; ask the organizers for help if either fails.



## Set up your local environment

- Install [Visual Studio Code (VS Code)](https://code.visualstudio.com/) on your laptop

- Install Cline, or the extension for your chosen coding agent, in **VS Code on your laptop**. For Cline with GPT UiO, follow [UiO's API setup guidance](https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/api-nokler-gjennom-gpt-uio.html): select the OpenAI Compatible provider, set the base URL to `https://gpt.uio.no/api/v1`, enter your personal API key, and select an available model. Test it with a short question. Setting up the extension in a Codespace does not necessarily configure the extension on your laptop, so check both. Keep API keys private; do not share them or commit them to Git.

- On macOS or Linux, install [Git](https://git-scm.com/) if needed; on Windows, install [GitHub Desktop](https://desktop.github.com/). Configure it to access your GitHub account, clone your own `<your_github_account>/responsible-ai` repository to your laptop, and check that you can commit and push a small change. Ask for help during the setup session if needed.

- Your `<your_github_account>/responsible-ai` repository is separate from the organizers' `ofrei-lab/OBiWoW-2026-responsible-ai` repository. **Do not clone the organizers' materials to your laptop**; for the workshop, they are available in the `OBiWoW-2026-responsible-ai/` folder in Codespaces. Keep your own work outside that folder, in your `responsible-ai` repository.

## If you do not have a GPT UiO API key

You can use a coding agent available through your own institution or an account you already have, subject to your institution's guidance. Check that it works both for the local part of the workshop and in your Codespace.

Two free options to try are:

- **Cline with a free model:** choose the Cline provider and look for a model marked `FREE` in its model selector. Availability and usage limits can change; see [Cline's free options](https://docs.cline.bot/core-workflows/task-management).
- **GitHub Copilot Free:** activate [Copilot Free](https://github.com/features/copilot/plans) on your GitHub account and install the GitHub Copilot extension in VS Code. It provides limited chat and agent usage; the interface differs from Cline, and the template does not currently preinstall the Copilot extension.

Test your chosen alternative before the workshop. Free usage may be limited.

## Checklist after the setup session

- [ ] I have a GitHub account.
- [ ] I have created my own `<your_github_account>/responsible-ai` repository from the [workshop template](https://github.com/datngu/workshop-template), or chosen another name if needed.
- [ ] I have created a Codespace for that repository and checked its environment as described in the template instructions.
- [ ] I have run both the Python and R check scripts in the Codespace and seen their success messages.
- [ ] I have a GPT UiO API key **or** another working coding-agent option, including a free option if appropriate.
- [ ] I have VS Code on my laptop, with Cline configured and tested with GPT UiO **or** my chosen alternative coding agent configured and tested locally.
- [ ] Git or GitHub Desktop on my laptop is configured to access my GitHub account; I have cloned my repository and tested a commit and push.
- [ ] I can use my chosen coding agent in the Codespace as well, or have asked the organizers for help with an alternative.
- [ ] After testing, I stopped my Codespace as explained in the template guide so it does not continue using my free quota.
