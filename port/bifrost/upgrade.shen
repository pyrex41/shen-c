(target "sys.shen")

(insert-after bifrost-check-symbol-p symbol?)
(define bifrost-check-symbol-p
  -> (and (symbol? alpha) (not (symbol? true))))

(insert-after bifrost-check-boolean-p boolean?)
(define bifrost-check-boolean-p
  -> (boolean? true))

(insert-after bifrost-check-not not)
(define bifrost-check-not
  -> (not false))

(insert-after bifrost-check-integer-p integer?)
(define bifrost-check-integer-p
  -> (and (integer? 3) (not (integer? 3.5))))

(insert-after (call if) bifrost-check-integer-p)
(if (and (bifrost-check-symbol-p) (and (bifrost-check-boolean-p) (and (bifrost-check-not) (bifrost-check-integer-p))))
    (output "BIFROST-PASS shen-c ~A~%" (version))
    (simple-error "shen-c kernel contract failed"))
