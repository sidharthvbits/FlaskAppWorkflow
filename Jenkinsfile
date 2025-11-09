
pipeline {
    agent any // it can run on any available executor (worker node).

    environment { # Environment variables are set here
        APP_NAME = 'flask-workout-app'
        PYTHON_VERSION = '3.9'
        VENV_DIR = 'venv'
        VERSION = "${env.BRANCH_NAME == 'main' ? '1.0' : '0.1'}.${env.BUILD_NUMBER}"
        BUILD_VERSION = "${VERSION}"
        DOCKER_REGISTRY = 'your-registry.com'
        DOCKER_IMAGE = "${DOCKER_REGISTRY}/${APP_NAME}"
    }

    // A cron based job - This triggers the pipeline to check for changes in source control (SCM) every 5 minutes (using cron syntax). It periodically checks if there are new commits to trigger the build.
    // Poll SCM every 5 minutes for changes
    triggers {
        pollSCM('H/5 * * * *')
    }

    // stages - defines various phases of the pipeline
    stages {
        // First stage that connects to Web based Version Control like Github. To check the stage executed sucessfully, we print messages at end of each stages using echo commands
        stage('Checkout') {
            steps {
                script {
                    echo "Checking out code..."
                    echo "Branch: ${env.BRANCH_NAME}"
                    echo "Build Number: ${env.BUILD_NUMBER}"
                    echo "Version: ${VERSION}"
                }
                checkout scm
            }
        }

        stage('Setup Environment') {
        // Stage to create python based virtual environment like we did manually earlier during development.
            steps {
                script {
                    echo "Setting up Python virtual environment..."
                    sh '''
                        python3 -m venv ${VENV_DIR}
                        . ${VENV_DIR}/bin/activate
                        pip install --upgrade pip
                        pip install -r requirements.txt
                    '''
                }
            }
        }
        // Using python based libraries like flake8 to automatically check of code quality. Helps us detect bottlenecks and even potential vulnerabilities.
        stage('Code Quality') {
            steps {
                script {
                    echo "Running code quality checks..."
                    sh '''
                        . ${VENV_DIR}/bin/activate
                        pip install pylint flake8

                        # Run pylint (continue on error)
                        pylint app.py || true

                        # Run flake8 (continue on error)
                        flake8 app.py --max-line-length=120 || true
                    '''
                }
            }
        }
        // Run the unit test by executing test_app.py
        stage('Unit Tests') {
            steps {
                script {
                    echo "Running unit tests..."
                    sh '''
                        . ${VENV_DIR}/bin/activate
                        export FLASK_ENV=testing

                        # Run tests with coverage
                        python -m pytest test_app.py -v --cov=app --cov-report=xml --cov-report=html --cov-report=term

                        # Generate JUnit XML for Jenkins
                        python -m pytest test_app.py --junitxml=test-results.xml
                    '''
                }
            }
            post {
                always {
                    // Publish test results
                    junit 'test-results.xml'

                    // Publish coverage reports
                    publishHTML([
                        allowMissing: false,
                        alwaysLinkToLastBuild: true,
                        keepAll: true,
                        reportDir: 'htmlcov',
                        reportFiles: 'index.html',
                        reportName: 'Coverage Report'
                    ])
                }
            }
        }

        // this stage, creates a version.txt file containing build and version information.
        stage('Build') {
            steps {
                script {
                    echo "Building application version ${VERSION}..."
                    sh '''
                        . ${VENV_DIR}/bin/activate

                        # Set version in environment
                        export BUILD_VERSION=${VERSION}
                        export BUILD_NUMBER=${BUILD_NUMBER}

                        # Build Python package
                        python setup.py sdist bdist_wheel

                        # Create version file
                        echo "${VERSION}" > version.txt
                        echo "Build: ${BUILD_NUMBER}" >> version.txt
                        echo "Branch: ${BRANCH_NAME}" >> version.txt
                        echo "Date: $(date)" >> version.txt
                        echo "Commit: ${GIT_COMMIT}" >> version.txt
                    '''
                }
            }
        }
        // Create a .tar.gz final file (containing key files) ready for deployment
        stage('Create Artifacts') {
            steps {
                script {
                    echo "Creating build artifacts..."
                    sh '''
                        # Create artifacts directory
                        mkdir -p artifacts

                        # Copy distribution files
                        cp dist/* artifacts/ || true

                        # Copy application files
                        cp app.py artifacts/
                        cp requirements.txt artifacts/
                        cp config.py artifacts/
                        cp version.txt artifacts/
                        cp -r templates artifacts/

                        # Create deployment package
                        tar -czf artifacts/${APP_NAME}-${VERSION}.tar.gz \
                            app.py \
                            requirements.txt \
                            config.py \
                            templates/ \
                            version.txt

                        # Create checksum
                        cd artifacts
                        sha256sum ${APP_NAME}-${VERSION}.tar.gz > ${APP_NAME}-${VERSION}.tar.gz.sha256

                        ls -lah
                    '''
                }
            }
        }
        // Builds a Docker image from the Dockerfile, tagged with the application version.

        stage('Docker Build') {
            when {
                branch 'main' // happens only if the branch is main (our stable branch)
            }
            steps {
                script {
                    echo "Building Docker image..."
                    sh '''
                        docker build \
                            --build-arg VERSION=${VERSION} \
                            --build-arg BUILD_NUMBER=${BUILD_NUMBER} \
                            -t ${APP_NAME}:${VERSION} \
                            -t ${APP_NAME}:latest \
                            .

                        # Save Docker image as artifact
                        docker save ${APP_NAME}:${VERSION} | gzip > artifacts/${APP_NAME}-${VERSION}-docker.tar.gz
                    '''
                }
            }
        }
        // Use python based package bandit for automatically detecting security leaks like say api key being accidently leaked in code etc.
        stage('Security Scan') {
            steps {
                script {
                    echo "Running security scans..."
                    sh '''
                        . ${VENV_DIR}/bin/activate
                        pip install safety bandit

                        # Check for known security vulnerabilities
                        safety check || true

                        # Run security linter
                        bandit -r app.py -f json -o bandit-report.json || true
                    '''
                }
            }
        }

        stage('Archive Artifacts') {
            steps {
                script {
                    echo "Archiving artifacts..."
                    archiveArtifacts artifacts: 'artifacts/*', fingerprint: true
                    archiveArtifacts artifacts: 'version.txt', fingerprint: true

                    // Store version info
                    writeFile file: 'build-info.txt', text: """
                    Build Information
                    =================
                    Application: ${APP_NAME}
                    Version: ${VERSION}
                    Build Number: ${BUILD_NUMBER}
                    Branch: ${env.BRANCH_NAME}
                    Git Commit: ${env.GIT_COMMIT}
                    Build Date: ${new Date()}
                    Jenkins URL: ${env.BUILD_URL}
                    """
                    archiveArtifacts artifacts: 'build-info.txt', fingerprint: true
                }
            }
        }

        stage('Deploy to Dev') {
            when {
                branch 'develop'
            }
            steps {
                script {
                    echo "Deploying to development environment..."
                    sh '''
                        echo "Deploying version ${VERSION} to DEV"
                    '''
                }
            }
        }

        stage('Deploy to Staging') {
            when {
                branch 'main'
            }
            steps {
                script {
                    echo "Deploying to staging environment..."
                    sh '''
                        echo "Deploying version ${VERSION} to STAGING"
                    '''
                }
            }
        }

        stage('Deploy to Production') {
            when {
                allOf {
                    branch 'main'
                    expression { return params.DEPLOY_TO_PROD }
                }
            }
            steps {
                input message: 'Deploy to Production?', ok: 'Deploy'
                script {
                    echo "Deploying to production environment..."
                    sh '''
                        echo "Deploying version ${VERSION} to PRODUCTION"
                    '''
                }
            }
        }
    }

    post {
        always {
            echo 'Cleaning up...'
            sh 'rm -rf ${VENV_DIR}'
        }
        success {
            echo "Build ${VERSION} completed successfully!"
            // Send notification (email, Slack, etc.)
            emailext(
                subject: "✅ Build Success: ${APP_NAME} v${VERSION}",
                body: """
Build ${BUILD_NUMBER} completed successfully!

Version: ${VERSION}
Branch: ${env.BRANCH_NAME}
Commit: ${env.GIT_COMMIT}

View build: ${env.BUILD_URL}
""",
                to: 'team@example.com'
            )
        }
        failure {
            echo "Build ${VERSION} failed!"
            emailext(
                subject: "❌ Build Failed: ${APP_NAME} v${VERSION}",
                body: """
Build ${BUILD_NUMBER} failed!

Version: ${VERSION}
Branch: ${env.BRANCH_NAME}

View build: ${env.BUILD_URL}
""",
                to: 'team@example.com'
            )
        }
    }

    parameters {
        booleanParam(name: 'DEPLOY_TO_PROD', defaultValue: false, description: 'Deploy to production?')
    }
}
