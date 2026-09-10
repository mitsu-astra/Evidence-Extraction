# Software Engineering Lab Internal I — SET-3
## Blood Bank Management System
### Complete Eclipse IDE + Git/GitHub + Maven + Docker Practical Guide

> **Important:** The faculty repository `sarasrija/Blood-Bank-Management-system` is read-only for you. Create your own GitHub repository and perform all Git operations on your own repository. Use the faculty repository only as the source of the exam project.

---

# 0. What You Will Use

- Eclipse IDE
- Eclipse Terminal or macOS Terminal
- Git
- GitHub account
- Maven
- Docker Desktop
- The original project:
  `https://github.com/sarasrija/Blood-Bank-Management-system.git`

Your own repository should be named:

```text
Blood-Bank-Management-System
```

---

# PART 0 — CREATE YOUR OWN GITHUB REPOSITORY

## Step 1 — Create a new repository

Open GitHub:

`https://github.com/`

Choose:

```text
+ → New repository
```

Enter:

```text
Repository name: Blood-Bank-Management-System
Visibility: Public
```

Do **not** initialize it with:

```text
README
.gitignore
License
```

Click:

```text
Create repository
```

Copy your repository HTTPS URL. It will look like:

```text
https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git
```

Replace `YOUR_USERNAME` everywhere in this guide with your actual GitHub username.

---

# PART 1 — GET THE EXAM PROJECT INTO YOUR REPOSITORY

## Step 2 — Open Eclipse Terminal

In Eclipse:

```text
Window → Show View → Terminal
```

If Terminal is not visible, use your normal macOS Terminal.

Go to Desktop:

```bash
cd ~/Desktop
```

---

## Step 3 — Clone the faculty repository

```bash
git clone https://github.com/sarasrija/Blood-Bank-Management-system.git original-blood-bank
```

This creates:

```text
Desktop/
└── original-blood-bank/
```

---

## Step 4 — Clone your own empty repository

```bash
git clone https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git
```

Now:

```text
Desktop/
├── original-blood-bank/
└── Blood-Bank-Management-System/
```

---

## Step 5 — Copy the exam project into your repository

```bash
cp -R original-blood-bank/. Blood-Bank-Management-System/
```

Enter your repository:

```bash
cd Blood-Bank-Management-System
```

Check:

```bash
ls
```

You should see at least:

```text
pom.xml
src
```

---

## Step 6 — Remove the original Git history

This is VERY IMPORTANT.

The copied project may contain the original repository's `.git` directory. Remove it:

```bash
rm -rf .git
```

Initialize a fresh Git repository:

```bash
git init
```

---

## Step 7 — Connect the project to YOUR GitHub repository

```bash
git remote add origin https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git
```

Verify:

```bash
git remote -v
```

You MUST see:

```text
origin  https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git (fetch)
origin  https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git (push)
```

If you see `sarasrija` here, STOP and fix the remote before continuing.

---

## Step 8 — Initial commit and push

```bash
git add .
```

```bash
git commit -m "Initial Blood Bank Management System"
```

Rename the branch to `main`:

```bash
git branch -M main
```

Push:

```bash
git push -u origin main
```

Now your own GitHub repository contains the exam project.

---

# PART 2 — IMPORT INTO ECLIPSE

## Step 9 — Import as Maven project

In Eclipse:

```text
File
→ Import
→ Maven
→ Existing Maven Projects
```

Select:

```text
~/Desktop/Blood-Bank-Management-System
```

Click:

```text
Finish
```

Wait for Maven dependencies to download.

Expected structure:

```text
Blood-Bank-Management-System
├── src
│   ├── main
│   │   ├── java
│   │   ├── resources
│   │   └── webapp
│   └── test
├── pom.xml
└── ...
```

---

# PART 3 — FIX THE SUPPLIED POM.XML

The supplied repository POM contains deliberate errors.

The important problems are:

1. `<scope>provided` is not closed.
2. MySQL artifact coordinates are invalid.
3. The Tomcat plugin is missing its `groupId`.
4. The project uses WAR packaging.
5. `finalName` is `BloodBankManagementSystem`.
6. Tomcat is configured for port `8080` and context path `/`.

---

## Step 10 — Fix Servlet API dependency

Open:

```text
pom.xml
```

Find the malformed dependency and replace it with:

```xml
<dependency>
    <groupId>javax.servlet</groupId>
    <artifactId>javax.servlet-api</artifactId>
    <version>4.0.1</version>
    <scope>provided</scope>
</dependency>
```

The error was:

```xml
<scope>provided
```

It must be:

```xml
<scope>provided</scope>
```

---

## Step 11 — Fix MySQL dependency

Replace the invalid MySQL dependency with:

```xml
<dependency>
    <groupId>com.mysql</groupId>
    <artifactId>mysql-connector-j</artifactId>
    <version>8.4.0</version>
</dependency>
```

The supplied POM uses an intentionally invalid artifact:

```text
mysql-connector-invalid-artifact
```

with version:

```text
99.99.99
```

---

## Step 12 — Correct JUnit dependency

Use:

```xml
<dependency>
    <groupId>junit</groupId>
    <artifactId>junit</artifactId>
    <version>4.13.2</version>
    <scope>test</scope>
</dependency>
```

---

## Step 13 — Correct Tomcat plugin

Use:

```xml
<plugin>
    <groupId>org.apache.tomcat.maven</groupId>
    <artifactId>tomcat7-maven-plugin</artifactId>
    <version>2.2</version>
    <configuration>
        <path>/</path>
        <port>8080</port>
    </configuration>
</plugin>
```

---

## Step 14 — Update Maven project in Eclipse

Save `pom.xml`.

Then:

```text
Right-click Project
→ Maven
→ Update Project
→ Apply and Close
```

---

# PART I — GIT & GITHUB COLLABORATION — 40 MARKS

Perform these commands from the project root:

```text
Blood-Bank-Management-System/
```

---

# Q1 — Set up this codebase on your local machine [2M]

## Command

```bash
git clone https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git
cd Blood-Bank-Management-System
```

### Purpose

`git clone` downloads the repository and creates a local working copy.

---

# Q2 — Verify remote server connections [2M]

## Command

```bash
git remote -v
```

Expected:

```text
origin  https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git (fetch)
origin  https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git (push)
```

### Remember

```text
fetch → remote address used to download
push  → remote address used to upload
```

---

# Q3 — Inspect staged, unstaged and untracked changes [2M]

Modify:

```text
src/main/webapp/index.jsp
```

Create:

```text
src/main/webapp/inventory.jsp
```

Then:

```bash
git status
```

This shows:

- staged changes
- unstaged changes
- untracked files

---

# Q4 — Create and switch to feature branch [2M]

## Command

```bash
git switch -c feature/donor-registration
```

This performs two operations at once:

```text
1. Creates branch
2. Switches to branch
```

Older Git syntax:

```bash
git checkout -b feature/donor-registration
```

---

# Q5 — Show local/remote branches and active branch [2M]

```bash
git branch -a
```

The active branch is marked with:

```text
*
```

To display only the active branch:

```bash
git branch --show-current
```

Expected:

```text
feature/donor-registration
```

---

# Q6 — Commit DonorServlet.java [2M]

Create or modify:

```text
src/main/java/com/bloodbank/servlet/DonorServlet.java
```

Stage only this file:

```bash
git add src/main/java/com/bloodbank/servlet/DonorServlet.java
```

Commit:

```bash
git commit -m "Add donor registration servlet"
```

---

# Q7 — Add web.xml to the last commit without changing its message [2M]

Stage:

```bash
git add src/main/webapp/WEB-INF/web.xml
```

Amend the previous commit:

```bash
git commit --amend --no-edit
```

### Meaning

```text
--amend  → modify the previous commit
--no-edit → keep the previous commit message
```

---

# Q8 — Retrieve remote updates without changing working files [2M]

```bash
git fetch origin
```

### Important distinction

```text
git fetch
```

downloads remote information but does not merge it into the current branch.

---

# Q9 — Merge latest remote main into current branch [2M]

```bash
git fetch origin
```

Then:

```bash
git merge origin/main
```

Complete answer:

```bash
git fetch origin
git merge origin/main
```

---

# Q10 — Rebase feature branch onto updated main [2M]

Make sure you are on:

```text
feature/donor-registration
```

Then:

```bash
git fetch origin
git rebase origin/main
```

This replays your feature commits on top of the latest `main`.

---

# Q11 — Cancel a failed rebase [2M]

If conflicts occur and the question asks to cancel the entire rebase:

```bash
git rebase --abort
```

This returns the repository to its state before the rebase started.

---

# Q12 — Safely undo a faulty commit while preserving history [2M]

Find the commit:

```bash
git log --oneline
```

Then:

```bash
git revert <commit-hash>
```

Example:

```bash
git revert a1b2c3d
```

### Important

`git revert` creates a NEW commit that reverses the old commit.

It preserves the commit history.

Do not use:

```bash
git reset --hard
```

for this question.

---

# Q13 — Undo last commit but keep changes staged [2M]

```bash
git reset --soft HEAD~1
```

Remember:

```text
--soft  → changes remain staged
--mixed → changes become unstaged
--hard  → changes are removed
```

---

# Q14 — Remove db-config.env from Git but keep local file [2M]

```bash
git rm --cached src/main/resources/db-config.env
```

Commit:

```bash
git commit -m "Remove db-config.env from version control"
```

The file remains on your local computer.

Recommended extra step:

```bash
echo "src/main/resources/db-config.env" >> .gitignore
```

Then:

```bash
git add .gitignore
git commit -m "Ignore database configuration file"
```

---

# Q15 — Temporarily store unfinished inventory.jsp changes [2M]

```bash
git stash push -m "unfinished inventory changes"
```

This:

- saves the uncommitted changes
- removes them from the working tree
- does not create a normal commit

You can now switch branches safely.

---

# Q16 — View and restore stash [2M]

View all stashes:

```bash
git stash list
```

Example:

```text
stash@{0}: On feature/donor-registration: unfinished inventory changes
```

Restore and remove the stash:

```bash
git stash pop
```

Or restore while keeping it:

```bash
git stash apply stash@{0}
```

---

# Q17 — Compare index.jsp between feature and main [2M]

```bash
git diff main..feature/donor-registration -- src/main/webapp/index.jsp
```

This shows line-by-line differences for only:

```text
src/main/webapp/index.jsp
```

---

# Q18 — Compact visual Git timeline [2M]

```bash
git log --oneline --graph --all --decorate
```

This shows:

- commits
- branches
- merges
- branch divergence

---

# Q19 — Merge completed feature into main [2M]

Switch to main:

```bash
git switch main
```

Merge:

```bash
git merge feature/donor-registration
```

If there are conflicts:

```bash
git status
```

Fix the files in Eclipse.

Then:

```bash
git add .
git commit
```

---

# Q20 — Push main and verify identical commit point [2M]

Push:

```bash
git push origin main
```

Fetch remote state:

```bash
git fetch origin
```

Show local commit:

```bash
git rev-parse HEAD
```

Show remote commit:

```bash
git rev-parse origin/main
```

The two hashes must be identical.

Also:

```bash
git status
```

You should see that your branch is up to date with `origin/main`.

---

# PART II — MAVEN JAVA APPLICATION DEVELOPMENT — 40 MARKS

# Q1 — POM Validation & Plugin Debugging [6M]

## Q1(a) XML schema violation [3M]

### Problem

The supplied POM contains:

```xml
<scope>provided
```

without the closing tag.

### Correct version

```xml
<scope>provided</scope>
```

### Correct dependency

```xml
<dependency>
    <groupId>javax.servlet</groupId>
    <artifactId>javax.servlet-api</artifactId>
    <version>4.0.1</version>
    <scope>provided</scope>
</dependency>
```

### Why Maven rejects it

`pom.xml` is XML. XML elements must be properly opened and closed. The malformed element prevents Maven from parsing the project model.

---

## Q1(b) Tomcat plugin [3M]

The plugin needs complete Maven coordinates.

Correct:

```xml
<plugin>
    <groupId>org.apache.tomcat.maven</groupId>
    <artifactId>tomcat7-maven-plugin</artifactId>
    <version>2.2</version>
    <configuration>
        <path>/</path>
        <port>8080</port>
    </configuration>
</plugin>
```

Run:

```bash
mvn tomcat7:run
```

---

# Q2 — Dependency Resolution & Lifecycle Failures [6M]

## Q2(a) MySQL dependency [3M]

The supplied POM has invalid coordinates:

```text
artifactId = mysql-connector-invalid-artifact
version = 99.99.99
```

Correct:

```xml
<dependency>
    <groupId>com.mysql</groupId>
    <artifactId>mysql-connector-j</artifactId>
    <version>8.4.0</version>
</dependency>
```

Run:

```bash
mvn compile
```

---

## Q2(b) Test dependency [3M]

Correct JUnit dependency:

```xml
<dependency>
    <groupId>junit</groupId>
    <artifactId>junit</artifactId>
    <version>4.13.2</version>
    <scope>test</scope>
</dependency>
```

Run:

```bash
mvn test-compile
```

---

# Q3 — Build Output Analysis [5M]

## Q3(a) Generated WAR filename [3M]

The POM contains:

```xml
<packaging>war</packaging>
```

and:

```xml
<finalName>BloodBankManagementSystem</finalName>
```

Run:

```bash
mvn clean package
```

Generated file:

```text
target/BloodBankManagementSystem.war
```

### Filename rule

Normally Maven uses:

```text
artifactId-version.packaging
```

But an explicitly configured:

```xml
<finalName>...</finalName>
```

overrides the normal base filename.

---

## Q3(b) Context path [2M]

The Tomcat configuration contains:

```xml
<path>/</path>
<port>8080</port>
```

Therefore the normal URL is:

```text
http://localhost:8080/
```

---

# Q4 — Maven Core Concepts [5M]

## Q4(a) pluginManagement vs plugins [3M]

### pluginManagement

Defines plugin versions/configuration for use or inheritance.

It does not, by itself, activate the plugin.

Example:

```xml
<pluginManagement>
    <plugins>
        <plugin>
            <groupId>org.apache.tomcat.maven</groupId>
            <artifactId>tomcat7-maven-plugin</artifactId>
            <version>2.2</version>
        </plugin>
    </plugins>
</pluginManagement>
```

### plugins

Actually declares a plugin in the project's build configuration.

Example:

```xml
<plugins>
    <plugin>
        <groupId>org.apache.tomcat.maven</groupId>
        <artifactId>tomcat7-maven-plugin</artifactId>
        <version>2.2</version>
    </plugin>
</plugins>
```

### Short answer

```text
pluginManagement = defines/configures plugins
plugins = declares plugins used by the project
```

---

## Q4(b) SNAPSHOT [2M]

```xml
<version>0.0.1-SNAPSHOT</version>
```

`SNAPSHOT` means the artifact is a development version and can change.

Maven may check for newer snapshot builds.

A release such as:

```text
1.0.0
```

is treated as a stable/final version.

Remember:

```text
SNAPSHOT → changing development version
RELEASE   → stable/final version
```

---

# Q5 — Environment Inspection & Debugging [5M]

## Q5(a) Maven JDK version [2M]

```bash
mvn -version
```

This displays:

```text
Maven version
Java version
Java home
OS
```

Do not answer only:

```bash
java -version
```

because the question asks for the Java environment Maven is using.

---

## Q5(b) Clean + package + full debug [3M]

```bash
mvn clean package -X
```

Meaning:

```text
clean   → removes previous target/
package → builds and packages the project
-X      → full Maven debug output
```

---

# Q6 — Local Repository & Dependency Structure [5M]

## Q6(a) Install blood-analytics.jar [3M]

General command:

```bash
mvn install:install-file \
-Dfile=blood-analytics.jar \
-DgroupId=<groupId> \
-DartifactId=<artifactId> \
-Dversion=<version> \
-Dpackaging=jar
```

If the POM specifies:

```text
groupId = com.bloodbank
artifactId = blood-analytics
version = 1.0
```

then:

```bash
mvn install:install-file -Dfile=blood-analytics.jar -DgroupId=com.bloodbank -DartifactId=blood-analytics -Dversion=1.0 -Dpackaging=jar
```

Use the exact coordinates specified by the POM in the exam.

---

## Q6(b) Dependency tree [2M]

```bash
mvn dependency:tree
```

This shows direct and transitive dependencies.

---

# Q7 — Test Execution Controls [4M]

## Q7(a) Maven test paths [2M]

Compiled test classes:

```text
target/test-classes/
```

JUnit/Surefire reports:

```text
target/surefire-reports/
```

---

## Q7(b) Run only BloodInventoryTest [1M]

```bash
mvn -Dtest=BloodInventoryTest test
```

---

## Q7(c) Ignore unit test failures [1M]

Flag:

```text
-Dmaven.test.failure.ignore=true
```

Example:

```bash
mvn package -Dmaven.test.failure.ignore=true
```

---

# Q8 — Dependency Analysis & Scope Management [4M]

## Q8(a) Analyze dependencies [1M]

```bash
mvn dependency:analyze
```

This can identify dependencies that are declared but apparently unused, among other dependency-usage issues.

---

## Q8(b) Why servlet API uses provided scope [3M]

Correct:

```xml
<scope>provided</scope>
```

The Servlet API is required to compile the application, but the servlet container, such as Tomcat, supplies it at runtime.

Therefore it should not normally be packaged inside the WAR.

If the scope is omitted, Maven may include the servlet API in the application, which can create duplicate servlet classes and classloading/version conflicts with the classes supplied by Tomcat.

### Exam answer

```text
provided means the dependency is available during compilation but supplied by the application server at runtime. This prevents the servlet API from being packaged unnecessarily inside the WAR. If omitted, duplicate servlet classes may be packaged into the WAR, causing classloading or version conflicts with Tomcat.
```

---

# PART III — DOCKERIZATION & CONTAINER MANAGEMENT — 20 MARKS

## Important project detail

This project is configured as a WAR application.

After:

```bash
mvn clean package
```

the expected artifact is:

```text
target/BloodBankManagementSystem.war
```

The question mentions:

```text
target/Blood-managent.jar (or .war)
```

For this project, use the actual generated WAR filename.

---

# Docker Q1 — Clone and inspect [2M]

```bash
cd ~/Desktop
```

Clone your own repository:

```bash
git clone https://github.com/YOUR_USERNAME/Blood-Bank-Management-System.git
```

Enter it:

```bash
cd Blood-Bank-Management-System
```

Check files:

```bash
ls
```

Check POM:

```bash
ls pom.xml
```

Build:

```bash
mvn clean package
```

---

# Docker Q2 — Create Dockerfile [3M]

In Eclipse:

```text
Right-click project
→ New
→ File
→ Dockerfile
```

Use:

```dockerfile
FROM openjdk:17-jdk-slim

WORKDIR /app

COPY target/BloodBankManagementSystem.war /app/BloodBankManagementSystem.war

EXPOSE 8080

CMD ["java", "-jar", "/app/BloodBankManagementSystem.war"]
```

Save.

### Note

The exam specifically requests `openjdk:17-jdk-slim` and permits a WAR. The above is the direct exam-style answer. In a production deployment, a WAR is normally deployed into a servlet container such as Tomcat unless the WAR is configured to be executable.

---

# Docker Q3 — Build custom image [2M]

From the project root:

```bash
docker build -t Bloodbankapp-image .
```

Check:

```bash
docker images
```

---

# Docker Q4 — Run container [2M]

```bash
docker run -d --name Bloodbank-app-container -p 8080:8080 Bloodbankapp-image
```

Meaning:

```text
-d                   → run in background
--name               → container name
-p 8080:8080         → host port : container port
Bloodbankapp-image   → image
```

---

# Docker Q5 — Show running containers [1M]

```bash
docker ps
```

---

# Docker Q6 — Show all containers [1M]

```bash
docker ps -a
```

This includes:

- running
- stopped
- exited
- created containers

---

# Docker Q7 — Enter container interactively [2M]

Try:

```bash
docker exec -it Bloodbank-app-container /bin/bash
```

If Bash does not exist:

```bash
docker exec -it Bloodbank-app-container /bin/sh
```

Inside the container:

```bash
ls
```

Inspect environment:

```bash
env
```

Exit:

```bash
exit
```

---

# Docker Q8 — Stop and restart [2M]

Stop:

```bash
docker stop Bloodbank-app-container
```

Restart:

```bash
docker start Bloodbank-app-container
```

Verify:

```bash
docker ps
```

---

# Docker Q9 — Save container state as image [2M]

Given container ID:

```text
0e993d2009a1
```

Run:

```bash
docker commit 0e993d2009a1 your_dockerhub_username/Bloodbankapp:v1
```

Example:

```bash
docker commit 0e993d2009a1 anurag123/Bloodbankapp:v1
```

Check:

```bash
docker images
```

---

# Docker Q10 — Login to Docker Hub [1M]

```bash
docker login
```

Enter your Docker Hub credentials or access token as prompted.

---

# Docker Q11 — Push image [1M]

```bash
docker push your_dockerhub_username/Bloodbankapp:v1
```

Example:

```bash
docker push anurag123/Bloodbankapp:v1
```

---

# Docker Q12 — Logout [1M]

```bash
docker logout
```

This ends the Docker Hub authentication session.

---

# QUICK REVISION SHEET

## Git Commands

```bash
git clone URL
git remote -v
git status
git switch -c feature/donor-registration
git branch -a
git branch --show-current
git add FILE
git commit -m "MESSAGE"
git commit --amend --no-edit
git fetch origin
git merge origin/main
git rebase origin/main
git rebase --abort
git revert HASH
git reset --soft HEAD~1
git rm --cached FILE
git stash
git stash list
git stash pop
git diff main..feature/donor-registration -- FILE
git log --oneline --graph --all --decorate
git switch main
git merge feature/donor-registration
git push origin main
git rev-parse HEAD
git rev-parse origin/main
```

---

## Maven Commands

```bash
mvn validate
mvn tomcat7:run
mvn compile
mvn test-compile
mvn clean package
mvn -version
mvn clean package -X
mvn install:install-file -Dfile=blood-analytics.jar -DgroupId=com.bloodbank -DartifactId=blood-analytics -Dversion=1.0 -Dpackaging=jar
mvn dependency:tree
mvn -Dtest=BloodInventoryTest test
mvn package -Dmaven.test.failure.ignore=true
mvn dependency:analyze
```

---

## Docker Commands

```bash
docker build -t Bloodbankapp-image .
docker run -d --name Bloodbank-app-container -p 8080:8080 Bloodbankapp-image
docker ps
docker ps -a
docker exec -it Bloodbank-app-container /bin/bash
docker stop Bloodbank-app-container
docker start Bloodbank-app-container
docker commit 0e993d2009a1 your_dockerhub_username/Bloodbankapp:v1
docker login
docker push your_dockerhub_username/Bloodbankapp:v1
docker logout
```

---

# MOST IMPORTANT COMMAND DIFFERENCES TO MEMORIZE

| Requirement | Command |
|---|---|
| Clone | `git clone URL` |
| Check remote | `git remote -v` |
| Check changes | `git status` |
| Create + switch branch | `git switch -c branch` |
| Branch list | `git branch -a` |
| Save changes | `git add FILE` |
| Commit | `git commit -m "message"` |
| Add file to previous commit | `git commit --amend --no-edit` |
| Download remote changes only | `git fetch origin` |
| Fetch + merge | `git pull` |
| Merge remote main | `git merge origin/main` |
| Rebase | `git rebase origin/main` |
| Cancel rebase | `git rebase --abort` |
| Undo commit preserving history | `git revert HASH` |
| Undo commit, keep staged | `git reset --soft HEAD~1` |
| Stop tracking but keep file | `git rm --cached FILE` |
| Temporarily save changes | `git stash` |
| Restore stash | `git stash pop` |
| Difference | `git diff` |
| Visual history | `git log --oneline --graph --all --decorate` |
| Push | `git push origin main` |
| Maven Java version | `mvn -version` |
| Maven debug | `mvn clean package -X` |
| Dependency tree | `mvn dependency:tree` |
| Dependency analysis | `mvn dependency:analyze` |
| Single test | `mvn -Dtest=BloodInventoryTest test` |
| Docker build | `docker build -t IMAGE .` |
| Docker run | `docker run -d --name NAME -p 8080:8080 IMAGE` |
| Running containers | `docker ps` |
| All containers | `docker ps -a` |
| Enter container | `docker exec -it NAME /bin/bash` |
| Stop | `docker stop NAME` |
| Start | `docker start NAME` |
| Container → image | `docker commit CONTAINER IMAGE` |
| Docker login | `docker login` |
| Docker push | `docker push IMAGE` |
| Docker logout | `docker logout` |

---

# EXAM-DAY ORDER

If you have to perform everything practically, follow this order:

```text
1. Create YOUR GitHub repository
        ↓
2. Clone faculty repository as original-blood-bank
        ↓
3. Clone YOUR repository
        ↓
4. Copy project files into YOUR repository
        ↓
5. Remove copied .git
        ↓
6. git init
        ↓
7. git remote add origin YOUR_REPOSITORY
        ↓
8. git add .
        ↓
9. Initial commit
        ↓
10. Push main
        ↓
11. Import YOUR project into Eclipse
        ↓
12. Fix pom.xml
        ↓
13. Maven Update Project
        ↓
14. Perform Git Q1–Q20
        ↓
15. Run Maven commands/Q1–Q8
        ↓
16. mvn clean package
        ↓
17. Create Dockerfile
        ↓
18. docker build
        ↓
19. docker run
        ↓
20. docker ps / exec / stop / start
        ↓
21. docker commit
        ↓
22. docker login
        ↓
23. docker push
        ↓
24. docker logout
```

---

# FINAL CHECKLIST

Before the practical is considered complete, verify:

```bash
git remote -v
```

shows **your** repository.

```bash
git branch
```

shows the correct active branch.

```bash
git status
```

has no unexpected changes.

```bash
mvn validate
```

passes after correcting the POM.

```bash
mvn clean package
```

creates:

```text
target/BloodBankManagementSystem.war
```

Docker image exists:

```bash
docker images
```

Container exists:

```bash
docker ps -a
```

Docker Hub image is pushed:

```text
YOUR_USERNAME/Bloodbankapp:v1
```

And finally:

```bash
docker logout
```

