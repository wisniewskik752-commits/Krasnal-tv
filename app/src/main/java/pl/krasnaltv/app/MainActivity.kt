package pl.krasnaltv.app

import android.app.Activity
import android.os.Bundle
import android.view.Gravity
import android.view.ViewGroup
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ListView
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import androidx.media3.common.MediaItem
import androidx.media3.common.Player
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.ui.PlayerView
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors

private data class Channel(val name: String, val group: String, val url: String)

class MainActivity : Activity() {
    private val playlistUrl = "https://raw.githubusercontent.com/wisniewskik752-commits/Krasnal-tv/main/krasnal-tv.m3u"
    private val epgUrl = "https://epg.ovh/pl.xml"
    private val executor = Executors.newSingleThreadExecutor()
    private val channels = mutableListOf<Channel>()
    private var visibleChannels = listOf<Channel>()
    private var player: ExoPlayer? = null
    private lateinit var playerView: PlayerView
    private lateinit var searchBox: EditText
    private lateinit var listView: ListView
    private lateinit var groupSpinner: Spinner
    private lateinit var groupAdapter: ArrayAdapter<String>
    private lateinit var status: TextView
    private lateinit var selected: TextView
    private lateinit var adapter: ArrayAdapter<String>
    private var activeGroup = "Wszystkie"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        buildUi()
        player = ExoPlayer.Builder(this).build().also { exo ->
            playerView.player = exo
            exo.addListener(object : Player.Listener {
                override fun onPlaybackStateChanged(playbackState: Int) {
                    status.text = when (playbackState) {
                        Player.STATE_BUFFERING -> "Buforowanie…"
                        Player.STATE_READY -> if (exo.isPlaying) "NA ŻYWO" else "Gotowe • naciśnij Play"
                        Player.STATE_ENDED -> "Transmisja zakończona"
                        else -> status.text
                    }
                }
                override fun onPlayerError(error: androidx.media3.common.PlaybackException) {
                    status.text = "Błąd odtwarzania źródła"
                }
            })
        }
        loadCatalog()
    }

    private fun buildUi() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), dp(12), dp(12), dp(8))
            setBackgroundColor(0xFF090D18.toInt())
        }
        val brand = TextView(this).apply {
            text = "KRASNAL TV"
            textSize = 24f
            setTextColor(0xFF65E0B5.toInt())
            gravity = Gravity.CENTER_VERTICAL
        }
        status = TextView(this).apply {
            text = "Uruchamianie…"
            textSize = 12f
            setTextColor(0xFF91A2BD.toInt())
        }
        playerView = PlayerView(this).apply {
            useController = true
            setBackgroundColor(0xFF000000.toInt())
        }
        selected = TextView(this).apply {
            text = "Nie wybrano kanału"
            textSize = 16f
            setTextColor(0xFFFFFFFF.toInt())
            setPadding(0, dp(8), 0, dp(8))
        }
        searchBox = EditText(this).apply {
            hint = "Szukaj kanału…"
            singleLine = true
            setTextColor(0xFFFFFFFF.toInt())
            setHintTextColor(0xFF91A2BD.toInt())
            setBackgroundColor(0xFF172238.toInt())
            addTextChangedListener(SimpleTextWatcher { renderChannels() })
        }
        val actions = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val refresh = Button(this).apply {
            text = "Odśwież"
            setOnClickListener { refreshCatalog() }
        }
        groupAdapter = ArrayAdapter(this, android.R.layout.simple_spinner_item, mutableListOf("Wszystkie")).also {
            it.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        }
        groupSpinner = Spinner(this).apply {
            adapter = groupAdapter
            onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
                override fun onItemSelected(parent: android.widget.AdapterView<*>?, view: android.view.View?, position: Int, id: Long) {
                    activeGroup = groupAdapter.getItem(position) ?: "Wszystkie"
                    renderChannels()
                }
                override fun onNothingSelected(parent: android.widget.AdapterView<*>?) = Unit
            }
        }
        actions.addView(refresh, LinearLayout.LayoutParams(0, dp(48), 1f))
        actions.addView(groupSpinner, LinearLayout.LayoutParams(0, dp(48), 1.5f))
        listView = ListView(this).apply {
            dividerHeight = dp(1)
            setBackgroundColor(0xFF111A2B.toInt())
            setOnItemClickListener { _, _, position, _ ->
                visibleChannels.getOrNull(position)?.let { playChannel(it) }
            }
        }
        adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, mutableListOf())
        listView.adapter = adapter
        root.addView(brand)
        root.addView(status)
        root.addView(playerView, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(210)))
        root.addView(selected)
        root.addView(searchBox)
        root.addView(actions)
        root.addView(listView, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        setContentView(root)
    }

    private fun loadCatalog() {
        val cache = File(cacheDir, "channels.m3u")
        val age = if (cache.exists()) System.currentTimeMillis() - cache.lastModified() else Long.MAX_VALUE
        if (cache.exists()) {
            runCatching { parseM3u(cache.readText()) }.getOrNull()?.let { cached ->
                channels.clear()
                channels.addAll(cached)
                updateGroups()
                renderChannels()
                status.text = "Katalog z pamięci podręcznej • ${channels.size} kanałów"
            }
        }
        if (!cache.exists() || age > 6 * 60 * 60 * 1000L) refreshCatalog()
        else executor.execute { refreshEpgCache() }
    }

    private fun refreshCatalog() {
        status.text = "Aktualizowanie katalogu…"
        executor.execute {
            try {
                val text = download(playlistUrl)
                File(cacheDir, "channels.m3u").writeText(text)
                val parsed = parseM3u(text)
                runOnUiThread {
                    channels.clear()
                    channels.addAll(parsed)
                    activeGroup = "Wszystkie"
                    updateGroups()
                    renderChannels()
                    status.text = "Katalog zaktualizowany • ${channels.size} kanałów"
                }
                refreshEpgCache()
            } catch (_: Exception) {
                runOnUiThread {
                    status.text = if (channels.isNotEmpty()) "Brak internetu • używam zapisanej listy" else "Nie udało się pobrać playlisty"
                    if (channels.isEmpty()) Toast.makeText(this, "Nie można pobrać listy kanałów", Toast.LENGTH_LONG).show()
                }
            }
        }
    }

    private fun refreshEpgCache() {
        val file = File(cacheDir, "guide.xml")
        val age = if (file.exists()) System.currentTimeMillis() - file.lastModified() else Long.MAX_VALUE
        if (!file.exists() || age > 12 * 60 * 60 * 1000L) {
            runCatching { file.writeText(download(epgUrl)) }
        }
    }

    private fun download(address: String): String {
        val connection = (URL(address).openConnection() as HttpURLConnection).apply {
            connectTimeout = 12000
            readTimeout = 20000
            setRequestProperty("User-Agent", "KRASNAL-TV-Android/0.1")
        }
        return try {
            if (connection.responseCode !in 200..299) error("HTTP ${connection.responseCode}")
            connection.inputStream.bufferedReader(Charsets.UTF_8).use { it.readText() }
        } finally {
            connection.disconnect()
        }
    }

    private fun parseM3u(text: String): List<Channel> {
        val lines = text.removePrefix("\uFEFF").lines()
        val result = mutableListOf<Channel>()
        val seen = mutableSetOf<String>()
        var name = "Bez nazwy"
        var group = "Inne"
        for (line in lines) {
            val value = line.trim()
            if (value.startsWith("#EXTINF", true)) {
                name = value.substringAfter(',', "Bez nazwy").trim()
                    .replace(Regex("\\s*\\[NIEZWERYFIKOWANY\\]", RegexOption.IGNORE_CASE), "")
                group = Regex("group-title=\"([^\"]*)\"", RegexOption.IGNORE_CASE)
                    .find(value)?.groupValues?.getOrNull(1) ?: "Inne"
            } else if (value.isNotEmpty() && !value.startsWith("#") &&
                (value.startsWith("https://") || value.startsWith("http://"))) {
                if (seen.add(value)) result.add(Channel(name, group, value))
            }
        }
        return result
    }

    private fun updateGroups() {
        val groups = listOf("Wszystkie") + channels.map { it.group }.distinct().sorted()
        groupAdapter.clear()
        groupAdapter.addAll(groups)
        groupAdapter.notifyDataSetChanged()
        val selectedIndex = groups.indexOf(activeGroup).let { if (it >= 0) it else 0 }
        groupSpinner.setSelection(selectedIndex, false)
        activeGroup = groups[selectedIndex]
    }

    private fun renderChannels() {
        val query = searchBox.text.toString().trim()
        visibleChannels = channels.filter {
            (activeGroup == "Wszystkie" || it.group == activeGroup) &&
                (it.name.contains(query, true) || it.group.contains(query, true))
        }
        adapter.clear()
        adapter.addAll(visibleChannels.map { "${it.name}  •  ${it.group}" })
        adapter.notifyDataSetChanged()
    }

    private fun playChannel(channel: Channel) {
        selected.text = channel.name
        status.text = "Łączenie…"
        player?.setMediaItem(MediaItem.fromUri(channel.url))
        player?.prepare()
        player?.playWhenReady = true
    }

    override fun onStop() {
        super.onStop()
        player?.pause()
    }

    override fun onDestroy() {
        player?.release()
        player = null
        executor.shutdown()
        super.onDestroy()
    }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()
}

private class SimpleTextWatcher(private val changed: () -> Unit) : android.text.TextWatcher {
    override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) = Unit
    override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) = changed()
    override fun afterTextChanged(s: android.text.Editable?) = Unit
}
