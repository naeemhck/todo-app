pipeline {
    agent any

    environment {
        APP_IMAGE = 'todo-app:latest'
        TEST_IMAGE = 'todo-app-selenium:latest'
        APP_CONTAINER = 'todo-app'
        DB_CONTAINER = 'todo-db'
        DB_NETWORK = 'todo-net'
        APP_URL = 'http://localhost:8000'
    }

    stages {
        stage('Code Linting') {
            steps {
                echo 'Linting app.py ...'
                sh '''
                    python3 -m py_compile app.py
                    echo "py_compile passed for app.py"
                    if command -v flake8 >/dev/null 2>&1; then
                      flake8 app.py --count --select=E9,F63,F7,F82 --show-source --statistics
                    elif python3 -m flake8 --version >/dev/null 2>&1; then
                      python3 -m flake8 app.py --count --select=E9,F63,F7,F82 --show-source --statistics
                    else
                      echo "flake8 is not available on this agent, skipping flake8 check"
                    fi
                '''
            }
        }

        stage('Code Build') {
            steps {
                echo 'Building the todo-app Docker image ...'
                sh '''
                    docker build -t todo-app:latest .
                    docker tag todo-app:latest "todo-app:${BUILD_NUMBER}"
                    docker images todo-app:latest
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                echo 'Deploying todo-db and todo-app on todo-net ...'
                withCredentials([string(credentialsId: 'mysql-root-password', variable: 'MYSQL_ROOT_PASSWORD')]) {
                    sh '''
                        set -e
                        docker network inspect todo-net >/dev/null 2>&1 || docker network create todo-net
                        if [ -n "$(docker ps -q -f name=^todo-db$)" ]; then
                          echo "todo-db is already running"
                        elif [ -n "$(docker ps -aq -f name=^todo-db$)" ]; then
                          echo "Starting existing todo-db container"
                          docker start todo-db
                        else
                          echo "Creating todo-db container (MySQL 8.0, database todos)"
                          docker run -d --name todo-db --network todo-net -e MYSQL_ROOT_PASSWORD="$MYSQL_ROOT_PASSWORD" -e MYSQL_DATABASE=todos mysql:8.0
                        fi
                        echo "Waiting for MySQL to be ready ..."
                        for i in $(seq 1 30); do
                          if docker exec todo-db mysqladmin ping -h localhost -uroot -p"$MYSQL_ROOT_PASSWORD" --silent 2>/dev/null; then
                            echo "MySQL is ready"
                            break
                          fi
                          sleep 2
                        done
                        docker rm -f todo-app || true
                        docker run -d --name todo-app --network todo-net -p 8000:8000 -e MYSQL_HOST=todo-db -e MYSQL_USER=root -e MYSQL_PASSWORD="$MYSQL_ROOT_PASSWORD" -e MYSQL_DATABASE=todos todo-app:latest
                        echo "Waiting for the app to respond on http://localhost:8000 ..."
                        for i in $(seq 1 30); do
                          if curl -fsS http://localhost:8000 >/dev/null 2>&1; then
                            echo "App is responding on port 8000"
                            break
                          fi
                          if [ "$i" = "30" ]; then
                            echo "App did not respond in time"
                            docker logs todo-app || true
                            exit 1
                          fi
                          sleep 2
                        done
                        curl -fsS http://localhost:8000 | head -c 500
                        echo
                    '''
                }
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                echo 'Building the Selenium test image and running the tests ...'
                sh '''
                    docker build -f Dockerfile.selenium -t todo-app-selenium:latest .
                    docker run --rm --network todo-net -v "$WORKSPACE:/workspace" -w /workspace -e APP_URL=http://todo-app:8000 todo-app-selenium:latest python3 -m pytest tests/test_todo.py -v --junitxml=report.xml
                '''
                junit allowEmptyResults: true, testResults: 'report.xml'
                archiveArtifacts artifacts: 'report.xml', fingerprint: true, allowEmptyArchive: false
            }
        }

        stage('Email Notification') {
            steps {
                script {
                    env.NOTIFY_STATUS = currentBuild.currentResult
                    try {
                        withCredentials([usernamePassword(credentialsId: 'gmail-smtp', usernameVariable: 'SMTP_USER', passwordVariable: 'SMTP_PASS')]) {
                            sh 'python3 scripts/send_email.py'
                            env.EMAIL_SENT = 'true'
                            echo 'Email notification sent using the gmail-smtp credential.'
                        }
                    } catch (Exception e) {
                        echo "WARNING: Email notification could not be sent: ${e.getMessage()}"
                        echo "Email is blocked until the 'gmail-smtp' Jenkins credential is added with a Gmail app password and SMTP is configured. The build result is not affected."
                    }
                }
            }
        }
    }

    post {
        always {
            script {
                if (env.EMAIL_SENT != 'true') {
                    env.NOTIFY_STATUS = currentBuild.currentResult
                    try {
                        withCredentials([usernamePassword(credentialsId: 'gmail-smtp', usernameVariable: 'SMTP_USER', passwordVariable: 'SMTP_PASS')]) {
                            sh 'python3 scripts/send_email.py'
                            env.EMAIL_SENT = 'true'
                            echo 'Email notification sent from post-build (gmail-smtp).'
                        }
                    } catch (Exception e) {
                        echo "WARNING: Email notification could not be sent: ${e.getMessage()}"
                        echo "Email is blocked until the 'gmail-smtp' Jenkins credential is added with a Gmail app password and SMTP is configured."
                    }
                }
            }
            junit allowEmptyResults: true, testResults: 'report.xml'
            archiveArtifacts artifacts: 'report.xml', fingerprint: true, allowEmptyArchive: true
        }
        success {
            echo 'Pipeline finished SUCCESSFULLY.'
        }
        failure {
            echo 'Pipeline finished with FAILURE. See the stage logs above.'
        }
    }
}
