;;; ACT-R model of a driver's decision at a signalised intersection.
;;;
;;; Buffers
;;;   imaginal   the current situation (six symbolic cues)
;;;   goal       control state and the result of the first evaluation
;;;   retrieval  a fact about stopping or clearing
;;;   manual     the response key: g = go, s = stop, y = yield
;;;
;;; Unambiguous cues are answered by one production. At a yellow light the cues
;;; conflict, so the model deliberates: it retrieves whether it can stop, then
;;; whether it can clear the intersection, and then decides. With practice,
;;; production compilation replaces the retrievals by situation-specific rules.
;;;
;;; The file can also be loaded by hand in the ACT-R GUI, using the defaults below.

(clear-all)

(defvar *learning* t)               ; t = learning on, nil = learning off
(defvar *run-seed* 0)               ; ACT-R gets this value + 1, it rejects 0
(defvar *prior-uses* 10)            ; PRIOR_FACT_USES in env/knowledge.py
(defvar *prior-age* 1000.0)         ; PRIOR_FACT_AGE_S in env/knowledge.py
(defvar *extra-parameters* nil)     ; only used by the sensitivity analysis

(defparameter *facts-file*
  (merge-pathnames "generated/facts.lisp" *load-truename*))

(define-model driver

  ;; Noise is on in both conditions, so learning and variability are not confounded.
  (sgp-fct (list :v nil :seed (list (1+ *run-seed*) 0)
                 :esc t :ans 0.25 :egs 0.5 :lf 0.5 :rt -2
                 :bll (if *learning* 0.5 nil)
                 :ul *learning*
                 :epl *learning*
                 :alpha 0.2))
  (when *extra-parameters* (sgp-fct *extra-parameters*))

  (chunk-type driving-task state stop-eval)
  (chunk-type situation light distance speed surface follower pedestrian)
  (chunk-type stop-fact relation speed surface distance result)
  (chunk-type clear-fact relation distance speed result)

  ;; green, yellow, red, low and high are already defined by ACT-R itself.
  (define-chunks start checking-stop checking-clear done
                 can-stop can-clear safe unsafe
                 unknown near mid far dry wet none close crossing)

  (load *facts-file*)

  ;; Facts were practised before the session. With learning off, activation is
  ;; fixed at the value it has at the start of a learning-on session.
  (if *learning*
      (set-all-base-levels *prior-uses* (- *prior-age*))
    (set-all-base-levels (- (log (/ *prior-uses* 0.5)) (* 0.5 (log *prior-age*)))))

  ;;; Unambiguous situations: one step, no retrieval

  (p pedestrian-yield
     =goal>
       isa        driving-task
       state      start
     =imaginal>
       isa        situation
       pedestrian crossing
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "y")

  (p red-stop
     =goal>
       isa        driving-task
       state      start
     =imaginal>
       isa        situation
       light      red
       pedestrian none
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "s")

  (p green-go
     =goal>
       isa        driving-task
       state      start
     =imaginal>
       isa        situation
       light      green
       pedestrian none
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "g")

  (p unknown-light-stop
     =goal>
       isa        driving-task
       state      start
     =imaginal>
       isa        situation
       light      unknown
       pedestrian none
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "s")

  ;;; Yellow light: evaluate stopping, then clearing, then decide

  (p yellow-retrieve-stop
     =goal>
       isa        driving-task
       state      start
     =imaginal>
       isa        situation
       light      yellow
       pedestrian none
       speed      =speed
       surface    =surface
       distance   =distance
     ?retrieval>
       state      free
   ==>
     =imaginal>
     =goal>
       state      checking-stop
     +retrieval>
       isa        stop-fact
       relation   can-stop
       speed      =speed
       surface    =surface
       distance   =distance)

  (p harvest-stop-request-go
     =goal>
       isa        driving-task
       state      checking-stop
     =imaginal>
       isa        situation
       speed      =speed
       distance   =distance
     =retrieval>
       isa        stop-fact
       relation   can-stop
       result     =result
     ?retrieval>
       state      free
   ==>
     =imaginal>
     =goal>
       state      checking-clear
       stop-eval  =result
     +retrieval>
       isa        clear-fact
       relation   can-clear
       distance   =distance
       speed      =speed)

  (p decide-stop
     =goal>
       isa        driving-task
       state      checking-clear
       stop-eval  safe
     =retrieval>
       isa        clear-fact
       relation   can-clear
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "s")

  (p decide-go
     =goal>
       isa        driving-task
       state      checking-clear
       stop-eval  unsafe
     =retrieval>
       isa        clear-fact
       relation   can-clear
       result     safe
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "g")

  ;; Dilemma zone: neither option is safe, so the following car decides.

  (p decide-dilemma-go
     =goal>
       isa        driving-task
       state      checking-clear
       stop-eval  unsafe
     =retrieval>
       isa        clear-fact
       relation   can-clear
       result     unsafe
     =imaginal>
       isa        situation
       follower   close
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "g")

  (p decide-dilemma-stop
     =goal>
       isa        driving-task
       state      checking-clear
       stop-eval  unsafe
     =retrieval>
       isa        clear-fact
       relation   can-clear
       result     unsafe
     =imaginal>
       isa        situation
       follower   none
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "s")

  ;;; A fact could not be recalled: stop, the safe default

  (p stop-fact-forgotten
     =goal>
       isa        driving-task
       state      checking-stop
     ?retrieval>
       buffer     failure
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "s")

  (p clear-fact-forgotten
     =goal>
       isa        driving-task
       state      checking-clear
     ?retrieval>
       buffer     failure
     ?manual>
       state      free
   ==>
     =goal>
       state      done
     +manual>
       cmd        press-key
       key        "s"))
