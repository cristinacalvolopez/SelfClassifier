property appTitle : "TST Clasificador"
property appURL : "http://127.0.0.1:5050"

on launcherPath()
	return quoted form of (POSIX path of (path to me) & "Contents/Resources/launcher.sh")
end launcherPath

on run
	try
		if (do shell script launcherPath() & " needs-setup") is "yes" then
			display dialog "Preparando la aplicación por primera vez." & return & return & ¬
				"Puede tardar unos minutos y necesita conexión a Internet." buttons {"Continuar"} ¬
				default button "Continuar" with title appTitle giving up after 8
		end if
		do shell script launcherPath() & " start"
	on error errMsg number errNum
		if errNum is not -128 then
			display dialog "No se ha podido iniciar la aplicación." & return & return & errMsg ¬
				buttons {"Cerrar"} default button "Cerrar" with title appTitle with icon stop
		end if
		return
	end try

	repeat
		try
			set choice to button returned of (display dialog ¬
				"La aplicación está en marcha en " & appURL & return & return & ¬
				"Las respuestas no se guardan. Pulsa «Detener» cuando termines." ¬
				buttons {"Detener", "Abrir en el navegador"} default button "Abrir en el navegador" ¬
				with title appTitle)
		on error number -128
			set choice to "Detener"
		end try
		if choice is "Detener" then exit repeat
		open location appURL
	end repeat
	stopServer()
end run

on stopServer()
	try
		do shell script launcherPath() & " stop"
	end try
end stopServer

on quit
	stopServer()
	continue quit
end quit
