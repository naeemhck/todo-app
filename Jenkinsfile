pipeline {
    agent any

    parameters {
        string(name: 'BRANCH', defaultValue: 'develop', description: 'Branch to build (develop or feature)')
        booleanParam(name: 'INTRODUCE_ERROR', defaultValue: false, description: 'Deliberately break the Docker build command to observe the failure output')
        booleanParam(name: 'PUSH_TO_DOCKERHUB', defaultValue: false, description: 'Log in to Docker Hub with the stored credentials and push the image')
        string(name: 'DOCKERHUB_USER', defaultValue: '', description: 'Docker Hub username (needed only when pushing)')
    }

    environment {
        IMAGE = 'todo-app:latest'
    }

    stages {
        stage('Code Checkout') {
            steps {
                git branch: params.BRANCH, url: 'https://github.com/naeemhck/todo-app.git'
            }
        }

        stage('Build') {
            steps {
                script {
                    if (params.INTRODUCE_ERROR) {
                        // Deliberate error: wrong Dockerfile name, to observe the failure output
                        sh 'docker build -t todo-app:latest -f Dockerfile.missing .'
                    } else {
                        sh 'docker build -t todo-app:latest .'
                    }
                }
            }
        }

        stage('Push to Docker Hub') {
            when {
                expression { params.PUSH_TO_DOCKERHUB }
            }
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                        echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                        docker tag todo-app:latest $DH_USER/todo-app:latest
                        docker push $DH_USER/todo-app:latest
                        docker logout
                    '''
                }
            }
        }

        stage('Deploy') {
            when {
                expression { params.BRANCH == 'develop' }
            }
            steps {
                sh '''
                    docker rm -f todo_container1 todo_container2 || true
                    docker run -d --name todo_container1 -p 8000:8000 todo-app:latest
                    docker run -d --name todo_container2 -p 8001:8000 todo-app:latest
                    sleep 3
                    docker ps --filter name=todo_container
                    curl -s http://localhost:8000/ | head -5
                    curl -s http://localhost:8001/ | head -5
                    docker stop todo_container1 todo_container2
                    docker rm todo_container1 todo_container2
                    docker ps -a --filter name=todo_container
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully. All stages passed.'
        }
        failure {
            echo 'Pipeline failed. Check the console output for the error.'
        }
        always {
            echo 'Pipeline execution finished.'
        }
    }
}
