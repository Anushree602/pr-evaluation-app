
pipeline {
    agent any

    environment {
        GITHUB_REPO = 'Anushree602/pr-evaluation-app'
        TEST_REPO = 'https://github.com/Anushree602/pr-evaluation-tests.git'
        APP_PORT = '5000'
    }

    stages {

        stage('Checkout Feature Branch') {
            steps {
                checkout scm

                sh '''
                    echo "Checking out PR source code"
                    git log -1 --oneline
                '''
            }
        }

        stage('Checkout Evaluation Script') {
            steps {
                dir('evaluator') {
                    git branch: 'main',
                        url: "${TEST_REPO}"
                }
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    ./venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Start Feature Application') {
            steps {
                sh '''
                    nohup ./venv/bin/python app.py \
                    > app.log 2>&1 &

                    echo $! > app.pid

                    for i in $(seq 1 30); do
                        if curl -fsS \
                        http://127.0.0.1:${APP_PORT}/health; then
                            echo "Application started"
                            exit 0
                        fi

                        sleep 2
                    done

                    cat app.log
                    exit 1
                '''
            }
        }

        stage('Run Evaluation') {
            steps {
                sh '''
                    ./venv/bin/python evaluator/evaluate.py \
                    --source "$WORKSPACE" \
                    --base-url http://127.0.0.1:${APP_PORT} \
                    --report "$WORKSPACE/evaluation-report.json"
                '''
            }
        }

        stage('Publish Report') {
            steps {
                archiveArtifacts artifacts:
                    'evaluation-report.json,app.log',
                    allowEmptyArchive: true
            }
        }

        stage('Check Score and Publish Status') {
            steps {
                script {
                    def report = readJSON(
                        file: 'evaluation-report.json'
                    )

                    def score = report.total_score

                    echo "Final score: ${score}/100"

                    def state = score >= 70 ?
                        'success' : 'failure'

                    withCredentials([
                        string(
                            credentialsId: 'github-pr-bot',
                            variable: 'GH_TOKEN'
                        )
                    ]) {
                        sh """
                            curl --fail -sS -X POST \
                              -H "Authorization: Bearer \$GH_TOKEN" \
                              -H "Accept: application/vnd.github+json" \
                              https://api.github.com/repos/${GITHUB_REPO}/statuses/${GIT_COMMIT} \
                              -d '{"state":"${state}","context":"pr-evaluation/score","description":"Evaluation score: ${score}/100"}'
                        """
                    }

                    if (score < 70) {
                        error("Score below 70. PR merge blocked.")
                    }
                }
            }
        }

        stage('Approve and Merge PR') {
            when {
                expression {
                    return env.CHANGE_ID != null
                }
            }

            steps {
                withCredentials([
                    string(
                        credentialsId: 'github-pr-bot',
                        variable: 'GH_TOKEN'
                    )
                ]) {
                    sh '''
                        set -eu

                        API="https://api.github.com/repos/${GITHUB_REPO}/pulls/${CHANGE_ID}"

                        echo "Approving PR..."

                        curl --fail -sS -X POST \
                          -H "Authorization: Bearer $GH_TOKEN" \
                          -H "Accept: application/vnd.github+json" \
                          "$API/reviews" \
                          -d '{"event":"APPROVE"}'

                        echo "Merging PR..."

                        curl --fail -sS -X PUT \
                          -H "Authorization: Bearer $GH_TOKEN" \
                          -H "Accept: application/vnd.github+json" \
                          "$API/merge" \
                          -d '{"merge_method":"squash"}'

                        echo "PR merged successfully."
                    '''
                }
            }
        }
    }

    post {
        always {
            sh '''
                if [ -f app.pid ]; then
                    kill "$(cat app.pid)" 2>/dev/null || true
                fi
            '''
        }

        success {
            echo 'Evaluation successful.'
        }

        failure {
            echo 'Evaluation failed. Check the report.'
        }
    }
}

