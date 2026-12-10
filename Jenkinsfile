// Jenkins recreation of the GitHub Actions pipeline (.github/workflows/ci.yml).
// Advanced challenge: same stages, Jenkins-native reporting (JUnit + HTML
// publisher) and notifications. Requires a Jenkins agent with Python 3.12+;
// `playwright install --with-deps` additionally needs apt/sudo on Linux.
pipeline {
    agent any

    parameters {
        booleanParam(name: 'FAILURE_DEMO', defaultValue: false,
            description: 'Run the deliberately failing demo test (failed-pipeline demonstration)')
    }

    environment {
        BASE_URL = 'https://mouthfulfoods.com/'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Python venv & dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Install Playwright browser') {
            steps {
                // --with-deps needs apt + sudo on the agent; drop it if
                // the agent image already carries the OS libraries.
                sh '.venv/bin/playwright install --with-deps chromium'
            }
        }

        stage('Run pytest suite') {
            steps {
                sh '''
                    .venv/bin/pytest \
                        --browser chromium \
                        --screenshot only-on-failure \
                        --html=reports/jenkins-report.html \
                        --self-contained-html \
                        --junitxml=reports/junit.xml
                '''
            }
        }

        stage('Failure demo (deliberate)') {
            when { expression { return params.FAILURE_DEMO } }
            steps {
                sh 'RUN_FAILURE_DEMO=1 .venv/bin/pytest tests/test_failure_demo.py --browser chromium --screenshot only-on-failure'
            }
        }
    }

    post {
        always {
            // Test reporting: JUnit results + archived HTML report and
            // failure screenshots (the Jenkins analogue of upload-artifact).
            junit testResults: 'reports/junit.xml', allowEmptyResults: true
            publishHTML(target: [
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'jenkins-report.html',
                reportName: 'Pytest Report'
            ])
            archiveArtifacts artifacts: 'reports/**, test-results/**',
                             allowEmptyArchive: true,
                             fingerprint: true
        }
        success {
            echo "Pipeline SUCCESS: pytest suite passed on ${env.BRANCH_NAME} build #${env.BUILD_NUMBER}"
        }
        failure {
            // Notification: configure SMTP/credentials on the Jenkins
            // controller, then uncomment the mail step (or wire Slack/
            // Teams). The echo keeps the demo honest without a mail server.
            echo "Pipeline FAILURE: notify the team (build #${env.BUILD_NUMBER}, ${env.BUILD_URL})"
            // mail to: 'team@example.com',
            //      subject: "CI FAILED: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
            //      body: "See ${env.BUILD_URL} — reports and screenshots are archived on the build."
        }
    }
}
