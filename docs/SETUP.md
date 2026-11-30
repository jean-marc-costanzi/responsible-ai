# Workshop setup

Join us on **Friday 4 December 2026, 14:00–15:00, on Zoom** for help setting up the tools needed for the workshop. The session is open to everyone registered for the main workshop; the Zoom link will be provided to registered participants.

## Prerequisites for everyone

- A [GitHub account](https://github.com/). Create one if you do not already have one. You will also need a new GitHub repository for your workshop exercises, where you can push changes.
- [VS Code](https://code.visualstudio.com/) with access to a coding agent. For UiO staff and students, the suggested setup is the Cline extension connected to GPT UiO. Request a personal API key in advance using the [UiO instructions](https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/bestilling-av-tilgang-til-gpt-uio-api.html). Install Cline and follow [UiO's API setup guidance](https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/api-nokler-gjennom-gpt-uio.html): select the OpenAI Compatible provider, set the base URL to `https://gpt.uio.no/api/v1`, enter your personal key, and select an available model. Keep the key private and do not commit it to Git. Participants from other institutions should follow their institution's guidance and arrange access to a coding agent.
- The operating-system-specific tools below.
- An SSH key for the workshop server. Follow the instructions for your operating system below and submit **only the public key** through Nettskjema; the form link will be provided before the pre-workshop session. Keep your private key and any passphrase private; never email or upload them.

We will provide SSH accounts on remote NREC servers with Python, R, and the required conda environment installed. After you submit your public key, we will provide your username and hostname for SSH connection. You will edit code on your laptop, push changes to GitHub, and pull and run them on the server. You can run the workshop exercises on the provided server, so you do not need to install Python, R, conda, or WSL on your laptop. Experienced participants are welcome to use their own local environment, but are responsible for configuring it and resolving any environment-specific issues. Please prepare server access even if you plan to work locally, so you have a fallback.

If you use an institution-managed laptop, contact your IT support if you need help installing software.

## macOS and Linux

- Install Git and configure it for your GitHub account. Check that you can push to a repository you own.
- Use `ssh` in a terminal to connect to the workshop server and `rsync` to transfer files. Install an SSH client and rsync if needed. Connection details will be provided later.

### Create an SSH key for the workshop server

Open a terminal and run:

```sh
ssh-keygen -t ed25519 -f ~/.ssh/workshop_nrec -C "workshop-nrec"
```

When prompted for a passphrase, you may leave it blank for this temporary workshop key. If the command says that the file already exists, do not overwrite it: choose a different filename. To display the public key, run (using the filename you chose):

```sh
cat ~/.ssh/workshop_nrec.pub
```

Copy the entire line beginning with `ssh-ed25519`. This is your public key. The private key is `workshop_nrec`, without `.pub`.

### Connect to the server

Once you have received your account details, add the following to `~/.ssh/config` (create the file if it does not exist). Replace the placeholders with your hostname and username, and adjust `IdentityFile` if you chose a different key filename:

```sshconfig
Host workshop-nrec
    HostName YOUR_HOSTNAME
    User YOUR_USERNAME
    IdentityFile ~/.ssh/workshop_nrec
    IdentitiesOnly yes
```

Then run `ssh workshop-nrec`. You can also use `workshop-nrec` as the host name with `rsync`.

## Windows

- Install [GitHub Desktop](https://desktop.github.com/) and sign in to your GitHub account. Check that you can push to a repository you own.
- Install [PuTTY](https://www.chiark.greenend.org.uk/~sgtatham/putty/) for the remote terminal and [WinSCP](https://winscp.net/) for transferring files. Server connection details will be provided later.

### Create an SSH key for the workshop server

1. Open **PuTTYgen**, installed with PuTTY. Leave the default key settings, then click **Generate**. Move the mouse over the blank area as instructed.
2. You may leave the passphrase blank for this temporary workshop key. Click **Save private key** and save the `.ppk` file somewhere safe on your laptop. Keep the file private - never email or upload it.
3. Copy the entire line from the box labelled **Public key for pasting into OpenSSH authorized_keys file**. Use the text in this box rather than the file produced by **Save public key**.

You will select the saved `.ppk` file in PuTTY when connecting to the server. You can also use it with WinSCP.

### Connect with PuTTY

Once you have received your account details:

1. Open PuTTY. Under **Session**, enter the hostname and select **SSH**.
2. Under **Connection → Data**, enter your username in **Auto-login username**.
3. Under **Connection → SSH → Auth → Credentials**, browse to your `.ppk` private key file.
4. Return to **Session**, enter a name such as `workshop-nrec` under **Saved Sessions**, and click **Save**. Click **Open** to connect.

To reconnect later, load the saved session and click **Open**.

### Transfer files with WinSCP

1. Open WinSCP and create a new site. Select **SFTP**, then enter your hostname and username.
2. Select **Advanced → SSH → Authentication** and browse to your `.ppk` private key file. Click **OK**.
3. Save the site if you wish, then click **Login**.
4. Use the file panels to transfer files between your laptop and the server.
