/*
 * OnMeeting C4 model — Level 1 (System Context), Level 2 (Containers), Level 3 (Components).
 * Phase 2 draft for review. Kept deliberately simple; layout flows top to bottom.
 * Scope: Phase A (ADR-0007). Elements tagged "Later" are Phase B or deferred.
 * Documentation pages: ../01-c4-system-context.md, ../02-c4-container.md, ../03-c4-components.md
 * The code level follows later.
 */
workspace "OnMeeting" "AI-powered meeting and team intelligence platform (AI-APP-02)." {

    model {
        # Keep each view limited to the relationships written below.
        !impliedRelationships false

        # People (docs/requirements/02-user-roles.md section 3)
        owner = person "Owner" "Workspace governance."
        admin = person "Admin" "Members and settings."
        pm = person "Project Manager" "Projects and recap approvals."
        member = person "Member" "Meetings and review."
        guest = person "Guest" "Invited, limited access."

        # OnMeeting
        onmeeting = softwareSystem "OnMeeting" "Meeting bot capture, transcripts with speakers, evidence-verified summary, transcript file and summary audio, approved recap email, cited Q&A." {

            group "Clients" {
                webApp = container "Web Application" "Meeting workspace, outputs, approvals, text assistant." "React + Vite + TypeScript" "Web Browser"
            }

            proxy = container "Reverse Proxy" "TLS, routing, WebSocket upgrade." "Product open" "Open"

            group "Backend - FastAPI" {
                api = container "API Application" "REST, auth, meetings, outputs, approvals, documents, webhooks." "Python, FastAPI" {
                    aRouters = component "API Routers" "REST endpoints and webhook endpoints." "FastAPI"
                    aAuth = component "Authentication and Authorization" "Session check, workspace and resource permissions. Used by every module." "Python module" "Shared"
                    group "Domain Modules" {
                        aUsers = component "Users and Workspaces" "Accounts, workspaces, members, invitations." "Python module"
                        aMeetings = component "Meetings and Recordings" "Meetings, bot capture requests, uploads, consent. LiveKit rooms in Phase B." "Python module"
                        aTranscripts = component "Transcripts and Speakers" "Transcript revisions, edits, speaker rename and merge." "Python module"
                        aDocuments = component "Documents" "Document upload and status." "Python module"
                        aSearch = component "Search and Chat History" "Authorized hybrid search, saved conversations." "Python module"
                        aFindings = component "AI Findings" "Verified and proposed findings, stale marks." "Python module"
                        aApprovals = component "Approvals" "Recap email proposals, decisions, audit trail." "Python module"
                        aOutputs = component "Meeting Outputs" "Transcript file, summary audio, authorized downloads." "Python module"
                        aWebhooks = component "Integration Webhooks" "Verifies and deduplicates Attendee and LiveKit events." "Python module"
                        aJobs = component "Job Management" "Starts background jobs and shows their status." "Python module, Celery client"
                    }
                    aRepos = component "Data Access - Repositories" "Workspace-scoped database and storage access." "SQLAlchemy" "Shared"
                }
                realtime = container "Realtime Gateway" "Live recording and text assistant WebSockets. Voice deferred." "Python, FastAPI WebSockets" {
                    rWs = component "WebSocket Handler" "Accepts recording and assistant connections." "FastAPI WebSockets"
                    rSession = component "Session and Authorization" "User, workspace, consent, listener audience." "Python module" "Shared"
                    group "Live Recording" {
                        rChunk = component "Audio Chunk Handler" "Receives numbered audio chunks." "Python module"
                        rBuffer = component "Recording Buffer" "Stores chunks durably and acknowledges them." "Python module"
                        rRecovery = component "Recovery Manager" "Reconnect, resend, gap detection." "Python module"
                        rFinalizer = component "Recording Finalizer" "Completes the recording and starts processing." "Python module" "Persistence"
                        rCaptions = component "Live Captions" "Streaming STT partial transcripts." "Python module"
                    }
                    group "Assistant - Text (voice deferred)" {
                        rInput = component "Question Input" "Text questions. VAD and STT for speech are deferred." "Python module"
                        rOrchestrator = component "Assistant Orchestrator" "Routes the question and builds a cited answer." "LangGraph"
                        rTools = component "Retrieval Tools" "Authorized hybrid search over meetings and documents." "Python module"
                        rTts = component "TTS Streaming" "Deferred: speaks the answer sentence by sentence." "Python module" "Later"
                        rBargeIn = component "Barge-in Controller" "Deferred: stops playback when the user speaks." "Python module" "Later"
                    }
                    rGateway = component "AI Provider Gateway" "Chooses local or company AI per capability and data policy." "Python module" "Shared"
                }
                meetingAgent = container "Meeting Agent" "Phase B: AI participant in LiveKit rooms." "Python, LiveKit Agents (candidate)" "Later"
            }

            group "Data" {
                database = container "Database" "Application data, vectors, LangGraph checkpoints." "PostgreSQL + pgvector" "Data"
                broker = container "Message Broker" "Celery jobs, cache, signals." "Redis" "Data"
                objectStorage = container "Object Storage" "Original media, documents, recordings, output files." "S3-compatible, product open" "Data,Open"
            }

            group "Background Workers - Celery" {
                mediaWorker = container "Media Worker" "Media preparation, STT, diarization, alignment." "Python, Celery, FFmpeg" {
                    mJob = component "Job Handler" "Takes media jobs from the queue." "Celery task"
                    mValidate = component "Media Validation" "Format, size, duration, readable streams." "Python module"
                    mFfmpeg = component "FFmpeg Processor" "Extracts and normalizes audio." "FFmpeg"
                    mSegment = component "Audio Segmentation" "Splits long audio on speech pauses." "Silero VAD (candidate)"
                    mStt = component "STT Adapter" "Transcribes each segment." "Python module"
                    mDiar = component "Diarization and Speaker Matching" "Who spoke when, enrolled voice matching." "Python module"
                    mAlign = component "Timestamp Alignment" "Rebuilds global timestamps across segments." "Python module"
                    mPersist = component "Transcript Persistence" "Saves the transcript revision and starts AI jobs." "Python module" "Persistence"
                    mGateway = component "AI Provider Gateway" "Chooses local or company AI per capability and data policy." "Python module" "Shared"
                }
                aiWorker = container "AI Worker" "Meeting Intelligence graph, output files, RAG indexing." "Python, Celery, LangGraph" {
                    iJob = component "AI Job Handler" "Takes intelligence and indexing jobs." "Celery task"
                    group "Meeting Intelligence" {
                        iGraph = component "LangGraph Orchestrator" "Runs the graph with PostgreSQL checkpoints." "LangGraph"
                        iExtract = component "Outcome Extraction" "Decisions, action items, risks, questions, summary." "Python module"
                        iVerify = component "Evidence Verification" "Checks quote, speaker, timestamp, and meaning." "Python module"
                        iFindings = component "Finding Persistence" "Saves findings and creates approval proposals." "Python module" "Persistence"
                    }
                    group "Meeting Outputs" {
                        iExport = component "Transcript Export" "Writes the JSON transcript file per revision." "Python module" "Persistence"
                        iAudio = component "Summary Audio" "Synthesizes the MP3 summary with TTS." "Python module, FFmpeg" "Persistence"
                    }
                    group "RAG Indexing" {
                        iParser = component "Source Parser" "Reads documents and transcript revisions." "Python module"
                        iChunk = component "Chunking Service" "Builds passages with source locations." "Python module"
                        iEmbed = component "Embedding Adapter" "Creates passage vectors." "Python module"
                        iIndex = component "Search Index Manager" "Writes and activates index versions." "pgvector" "Persistence"
                    }
                    iGateway = component "AI Provider Gateway" "Chooses local or company AI per capability and data policy." "Python module" "Shared"
                }
                integrationWorker = container "Integration Worker" "Approved recap email, Attendee bots, recording import." "Python, Celery, HTTPX" {
                    gJob = component "Integration Job Handler" "Takes approval and meeting bot jobs." "Celery task"
                    group "Action Approval" {
                        gGraph = component "Approval Graph" "Pauses for a human decision and resumes after restart." "LangGraph"
                        gRecheck = component "Permission and Payload Recheck" "Approver rights, exact approved version." "Python module"
                        gLedger = component "Execution Ledger" "One execution per approved action." "Python module"
                        gExecutor = component "Recap Email Sender" "Sends the approved recap once." "Python module" "Persistence"
                    }
                    group "Meeting Bots" {
                        gAttendee = component "Attendee Adapter" "Creates bots with a deduplication key." "HTTPX"
                        gBotState = component "Bot State Tracker" "Maps and reconciles bot states." "Python module"
                        gImporter = component "Recording Importer" "Downloads, checksums, stores, starts processing." "HTTPX" "Persistence"
                    }
                }
                scheduler = container "Scheduler" "Recovery, reconciliation, retention sweeps." "Celery beat"
            }

            localAi = container "Local AI Inference" "Optional local models: LLM, STT, TTS, embeddings, rerank, diarization. Separate instances for batch and real-time." "vLLM, TEI, faster-whisper, pyannote (candidates)" "Local AI"
        }

        # External systems
        livekit = softwareSystem "LiveKit" "Phase B: native video meetings and recording (Egress). Self-hosted." "External,Later"
        attendee = softwareSystem "Attendee" "External meeting bot. Self-hosted, Elastic License 2.0. Validation pending." "External"
        aiApis = softwareSystem "Company AI APIs" "Hosted LLM, STT, TTS, embeddings. Optional, policy permitting." "External,Open"
        email = softwareSystem "Email Service" "Approved recap emails. Provider open (DEC-014)." "External"
        platforms = softwareSystem "Google Meet / Zoom / MS Teams" "External meeting platforms." "External"

        # Level 1 relationships
        owner -> onmeeting "Uses"
        admin -> onmeeting "Uses"
        pm -> onmeeting "Uses"
        member -> onmeeting "Uses"
        guest -> onmeeting "Uses"
        onmeeting -> livekit "Phase B: rooms, tokens, recordings" "" "Later"
        onmeeting -> attendee "REST API (HTTPX), receives signed webhooks"
        onmeeting -> aiApis "AI requests" "" "Optional"
        onmeeting -> email "Sends approved recaps"
        attendee -> platforms "Bot joins and records"

        # Level 2 relationships, top to bottom
        owner -> webApp "Uses" "HTTPS"
        admin -> webApp "Uses" "HTTPS"
        pm -> webApp "Uses" "HTTPS"
        member -> webApp "Uses" "HTTPS"
        guest -> webApp "Uses" "HTTPS"

        webApp -> proxy "Calls" "HTTPS, WebSocket"
        webApp -> livekit "Phase B: meeting media" "WebRTC" "Later"

        proxy -> api "Routes" "REST"
        proxy -> realtime "Routes" "WebSocket"

        api -> database "Reads and writes" "SQL"
        api -> broker "Enqueues jobs" "Celery"
        api -> objectStorage "Stores media and documents" "S3 API"
        api -> livekit "Phase B: rooms and tokens" "" "Later"
        realtime -> objectStorage "Writes recording chunks" "S3 API"
        realtime -> localAi "Streaming STT, TTS, LLM"
        realtime -> aiApis "Hosted AI" "HTTPS" "Optional"
        meetingAgent -> livekit "Phase B: joins rooms" "WebRTC" "Later"

        broker -> mediaWorker "Delivers jobs" "Celery"
        broker -> aiWorker "Delivers jobs" "Celery"
        broker -> integrationWorker "Delivers jobs" "Celery"
        scheduler -> broker "Schedules sweeps" "Celery beat"

        mediaWorker -> localAi "Batch STT, diarization"
        aiWorker -> localAi "LLM, embeddings, rerank, TTS"
        aiWorker -> objectStorage "Reads documents, stores output files" "S3 API"
        aiWorker -> aiApis "Hosted AI" "HTTPS" "Optional"
        integrationWorker -> attendee "Bots and recordings" "REST API, HTTPX"
        integrationWorker -> email "Sends approved recap" "SMTP or email API"
        attendee -> api "Bot state events" "Signed webhooks"
        livekit -> objectStorage "Phase B: Egress uploads recordings" "S3 API" "Later"

        # Level 3 - API Application
        webApp -> aRouters "Calls through the proxy" "HTTPS"
        attendee -> aRouters "Bot state events" "Signed webhooks"
        livekit -> aRouters "Phase B: room and recording events" "Signed webhooks" "Later"
        aRouters -> aAuth "Every request"
        aAuth -> aUsers "Allowed requests"
        aAuth -> aMeetings "Allowed requests"
        aAuth -> aTranscripts "Allowed requests"
        aAuth -> aDocuments "Allowed requests"
        aAuth -> aSearch "Allowed requests"
        aAuth -> aFindings "Allowed requests"
        aAuth -> aApprovals "Allowed requests"
        aAuth -> aOutputs "Allowed requests"
        aAuth -> aWebhooks "Verified events"
        aAuth -> aJobs "Allowed requests"
        aUsers -> aRepos "Uses"
        aMeetings -> aRepos "Uses"
        aTranscripts -> aRepos "Uses"
        aDocuments -> aRepos "Uses"
        aSearch -> aRepos "Uses"
        aFindings -> aRepos "Uses"
        aApprovals -> aRepos "Uses"
        aOutputs -> aRepos "Uses"
        aWebhooks -> aRepos "Uses"
        aJobs -> aRepos "Uses"
        aRepos -> database "SQL"
        aRepos -> objectStorage "S3 API"
        aJobs -> broker "Enqueues jobs" "Celery"
        aMeetings -> livekit "Phase B: rooms and tokens" "" "Later"

        # Level 3 - Realtime Gateway
        webApp -> rWs "Connects through the proxy" "WebSocket"
        rWs -> rSession "Every connection"
        rSession -> rChunk "Recording session"
        rSession -> rInput "Assistant session"
        rChunk -> rBuffer "Chunks"
        rBuffer -> rRecovery "Acknowledged ranges"
        rRecovery -> rFinalizer "Complete recording"
        rBuffer -> rCaptions "Audio for live captions"
        rInput -> rOrchestrator "Question"
        rOrchestrator -> rTools "Finds evidence"
        rOrchestrator -> rTts "Answer text"
        rTts -> rBargeIn "Playback"
        rCaptions -> rGateway "Streaming STT"
        rOrchestrator -> rGateway "LLM"
        rTts -> rGateway "TTS"
        rSession -> database "Permissions" "SQL"
        rBuffer -> objectStorage "Stores chunks" "S3 API"
        rFinalizer -> broker "Starts media job" "Celery"
        rTools -> database "Hybrid search" "SQL, pgvector"
        rGateway -> localAi "Local inference"
        rGateway -> aiApis "Hosted AI" "HTTPS" "Optional"

        # Level 3 - Media Worker
        broker -> mJob "Media job" "Celery"
        mJob -> mValidate "Starts"
        mValidate -> mFfmpeg "Valid media"
        mFfmpeg -> mSegment "Normalized audio"
        mSegment -> mStt "Segments"
        mStt -> mDiar "Text with times"
        mDiar -> mAlign "Speaker turns"
        mAlign -> mPersist "Aligned transcript"
        mStt -> mGateway "STT"
        mDiar -> mGateway "Diarization, voice embeddings"
        mValidate -> objectStorage "Reads original" "S3 API"
        mPersist -> database "Transcript revision" "SQL"
        mPersist -> broker "Starts AI jobs" "Celery"
        mGateway -> localAi "Local inference"
        mGateway -> aiApis "Hosted AI" "HTTPS" "Optional"

        # Level 3 - AI Worker
        broker -> iJob "AI job" "Celery"
        iJob -> iGraph "Meeting intelligence job"
        iJob -> iParser "Indexing job"
        iJob -> iExport "Export job"
        iFindings -> iAudio "Summary text"
        iExport -> objectStorage "JSON transcript" "S3 API"
        iAudio -> iGateway "TTS"
        iAudio -> objectStorage "MP3 summary" "S3 API"
        iGraph -> iExtract "Transcript revision"
        iExtract -> iVerify "Proposed findings"
        iVerify -> iFindings "Verified or unverified"
        iParser -> iChunk "Text with locations"
        iChunk -> iEmbed "Passages"
        iEmbed -> iIndex "Vectors"
        iExtract -> iGateway "LLM"
        iVerify -> iGateway "LLM judge"
        iEmbed -> iGateway "Embeddings"
        iGraph -> database "Checkpoints" "SQL"
        iFindings -> database "Findings, proposals" "SQL"
        iParser -> objectStorage "Reads documents" "S3 API"
        iIndex -> database "Passages and vectors" "SQL, pgvector"
        iGateway -> localAi "Local inference"
        iGateway -> aiApis "Hosted AI" "HTTPS" "Optional"

        # Level 3 - Integration Worker
        broker -> gJob "Integration job" "Celery"
        gJob -> gGraph "Approval job"
        gJob -> gAttendee "Meeting bot job"
        gGraph -> gRecheck "Decision recorded"
        gRecheck -> gLedger "Still allowed"
        gLedger -> gExecutor "Claimed once"
        gAttendee -> gBotState "Bot created"
        gBotState -> gImporter "Recording ready"
        gGraph -> database "Checkpoints, decisions" "SQL"
        gLedger -> database "Execution records" "SQL"
        gExecutor -> database "Records delivery" "SQL"
        gExecutor -> email "Sends approved recap" "SMTP or email API"
        gAttendee -> attendee "Creates bots, polls state" "REST API, HTTPX"
        gImporter -> attendee "Downloads recording" "HTTPS"
        gImporter -> objectStorage "Stores original" "S3 API"
        gImporter -> broker "Starts media job" "Celery"
    }

    views {

        systemContext onmeeting "SystemContext" "Level 1: who uses OnMeeting and which systems it depends on." {
            include *
            autoLayout tb
        }

        container onmeeting "Containers" "Level 2: the running parts of OnMeeting." {
            include *
            include platforms
            autoLayout tb
        }

        component api "ApiComponents" "Level 3: API Application." {
            include *
            autoLayout tb
        }

        component realtime "RealtimeComponents" "Level 3: Realtime Gateway." {
            include *
            autoLayout tb
        }

        component mediaWorker "MediaWorkerComponents" "Level 3: Media Worker." {
            include *
            autoLayout tb
        }

        component aiWorker "AiWorkerComponents" "Level 3: AI Worker." {
            include *
            autoLayout tb
        }

        component integrationWorker "IntegrationWorkerComponents" "Level 3: Integration Worker." {
            include *
            autoLayout tb
        }

        styles {
            element "Element" {
                color #ffffff
            }
            element "Person" {
                shape Person
                background #2563eb
                stroke #1e40af
            }
            element "Software System" {
                background #1d4ed8
                stroke #1e3a8a
            }
            element "Container" {
                background #2563eb
                stroke #1e40af
            }
            element "Component" {
                background #334155
                stroke #64748b
            }
            element "Shared" {
                background #1e3a8a
                stroke #3b82f6
            }
            element "Persistence" {
                background #14532d
                stroke #22c55e
            }
            element "Web Browser" {
                shape WebBrowser
            }
            element "Data" {
                shape Cylinder
                background #1e293b
                stroke #475569
            }
            element "Local AI" {
                background #0f766e
                stroke #115e59
            }
            element "External" {
                background #64748b
                stroke #475569
            }
            element "Open" {
                border dashed
            }
            element "Later" {
                stroke #f59e0b
            }
            relationship "Relationship" {
                style solid
                routing Direct
            }
            relationship "Optional" {
                style dashed
            }
            relationship "Later" {
                style dotted
                color #f59e0b
            }
        }
    }
}
