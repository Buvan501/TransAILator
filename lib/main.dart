import 'dart:async';
import 'package:flutter/material.dart';

void main() => runApp(const TranslateApp());

/// App-level constants & theme
const _kPrimaryBlue = Color(0xFF3B82F6);
const _kAccentGreen = Color(0xFF10B981);
const _kAccentPurple = Color(0xFF8B5CF6);
const _kCardDark = Color(0xFF071024);
const _kCardLight = Colors.white;
const _kBorderDark = Color(0xFF1E3A8A);

ThemeData _buildLightTheme() => ThemeData(
  useMaterial3: true,
  scaffoldBackgroundColor: const Color(0xFFF6F7FB),
  colorScheme: ColorScheme.fromSeed(seedColor: _kPrimaryBlue, brightness: Brightness.light),
  textTheme: Typography.material2018(platform: TargetPlatform.android).black,
);

ThemeData _buildDarkTheme() => ThemeData(
  useMaterial3: true,
  scaffoldBackgroundColor: Colors.black,
  colorScheme: ColorScheme.fromSeed(seedColor: _kPrimaryBlue, brightness: Brightness.dark),
  textTheme: Typography.material2018(platform: TargetPlatform.android).white,
);

/// Root app (manages theme)
class TranslateApp extends StatefulWidget {
  const TranslateApp({Key? key}) : super(key: key);

  @override
  State<TranslateApp> createState() => _TranslateAppState();
}

class _TranslateAppState extends State<TranslateApp> {
  ThemeMode _mode = ThemeMode.dark;

  void _toggleTheme() => setState(() => _mode = _mode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Translate',
      debugShowCheckedModeBanner: false,
      themeMode: _mode,
      theme: _buildLightTheme(),
      darkTheme: _buildDarkTheme(),
      home: HomeScreen(themeMode: _mode, onToggleTheme: _toggleTheme),
    );
  }
}

/// Home Screen
class HomeScreen extends StatefulWidget {
  final ThemeMode themeMode;
  final VoidCallback onToggleTheme;
  const HomeScreen({Key? key, required this.themeMode, required this.onToggleTheme}) : super(key: key);

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final TextEditingController _controller = TextEditingController();
  String _translated = '';
  bool _loading = false;
  String _from = 'CH';
  String _to = 'EN';

  Timer? _debounce;
  void _onTextChangedDebounced(String text) {
    _debounce?.cancel();
    _debounce = Timer(const Duration(milliseconds: 700), () {
      // placeholder for auto-translate if desired
    });
  }

  @override
  void initState() {
    super.initState();
    _controller.addListener(() => _onTextChangedDebounced(_controller.text));
  }

  @override
  void dispose() {
    _debounce?.cancel();
    _controller.dispose();
    super.dispose();
  }

  Future<void> _translate() async {
    final txt = _controller.text.trim();
    if (txt.isEmpty) {
      _showSnack('Type something to translate');
      return;
    }
    setState(() => _loading = true);

    try {
      final res = await fakeTranslate(txt, _from, _to);
      if (!mounted) return;
      setState(() => _translated = res);
    } catch (e) {
      _showSnack('Translate failed');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _swapLangs() {
    setState(() {
      final tmp = _from;
      _from = _to;
      _to = tmp;
    });
  }

  void _clear() {
    _controller.clear();
    setState(() => _translated = '');
  }

  void _showSnack(String message) => ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));

  @override
  Widget build(BuildContext context) {
    final isDark = widget.themeMode == ThemeMode.dark;
    final textTheme = Theme.of(context).textTheme;

    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16.0, vertical: 12.0),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Header(
              title: 'Translate',
              subtitle: 'Communication across languages',
              isDark: isDark,
              onToggleTheme: widget.onToggleTheme,
              themeMode: widget.themeMode,
            ),
            const SizedBox(height: 12),
            AnimatedContainer(
              duration: const Duration(milliseconds: 300),
              decoration: BoxDecoration(
                color: isDark ? _kCardDark : _kCardLight,
                borderRadius: BorderRadius.circular(18),
                border: Border.all(color: isDark ? _kBorderDark : _kPrimaryBlue.withOpacity(0.12), width: 1.6),
                boxShadow: [
                  if (!isDark)
                    BoxShadow(
                      color: Colors.black.withOpacity(0.03),
                      blurRadius: 12,
                      offset: const Offset(0, 6),
                    ),
                ],
              ),
              padding: const EdgeInsets.fromLTRB(16, 12, 12, 12),
              child: InputCard(
                controller: _controller,
                from: _from,
                to: _to,
                onSwap: _swapLangs,
                isDark: isDark,
                micPressed: () => _showSnack('Mic (visual only)'),
              ),
            ),
            const SizedBox(height: 12),
            ActionRow(
              loading: _loading,
              onTranslate: _translate,
              onClear: _clear,
            ),
            const SizedBox(height: 12),
            AnimatedSwitcher(
              duration: const Duration(milliseconds: 300),
              switchInCurve: Curves.easeOut,
              child: _translated.isNotEmpty
                  ? Container(
                key: const ValueKey('translated'),
                width: double.infinity,
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: isDark ? const Color(0xFF071024) : Colors.white,
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: isDark ? Colors.white12 : Colors.black12),
                ),
                child: SelectableText(_translated, style: textTheme.bodyLarge),
              )
                  : const SizedBox.shrink(),
            ),
            const SizedBox(height: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Conversation section
                  Padding(
                    padding: const EdgeInsets.only(bottom: 12.0),
                    child: Text('Conversation',
                      style: textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.bold,
                          color: isDark ? Colors.white70 : Colors.black54
                      ),
                    ),
                  ),

                  // Feature tiles
                  Expanded(
                    child: FeatureSection(
                      isDark: isDark,
                      onCamera: () => _showSnack('Camera tapped'),
                      onConversation: () => _showSnack('Conversation tapped'),
                      onLive: () => _showSnack('Live tapped'),
                    ),
                  ),

                  // Screen section
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: isDark ? _kCardDark : _kCardLight,
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(
                          color: isDark ? Colors.white12 : Colors.black12,
                          width: 1.0
                      ),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Container(
                              padding: const EdgeInsets.all(10),
                              decoration: BoxDecoration(
                                color: const Color(0xFFFF9800).withOpacity(0.2),
                                shape: BoxShape.circle,
                              ),
                              child: const Icon(Icons.screenshot_monitor, color: Color(0xFFFF9800)),
                            ),
                            const SizedBox(width: 12),
                            Text('Screen Translation',
                              style: textTheme.titleMedium?.copyWith(
                                  fontWeight: FontWeight.bold,
                                  color: isDark ? Colors.white : Colors.black87
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Text(
                          'Browse pages in your native language as screen content is translated in real time.',
                          style: textTheme.bodyMedium?.copyWith(
                              color: isDark ? Colors.white70 : Colors.black54
                          ),
                        ),
                        const SizedBox(height: 16),
                        SizedBox(
                          width: double.infinity,
                          child: ElevatedButton(
                            onPressed: () => _showSnack('Screen translation enabled'),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: _kPrimaryBlue,
                              foregroundColor: Colors.white,
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(12),
                              ),
                              padding: const EdgeInsets.symmetric(vertical: 16),
                            ),
                            child: const Text('Enable Screen Translation'),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ]),
        ),
      ),
    );
  }
}

/// Header widget
class Header extends StatelessWidget {
  final String title;
  final String subtitle;
  final bool isDark;
  final ThemeMode themeMode;
  final VoidCallback onToggleTheme;

  const Header({
    Key? key,
    required this.title,
    required this.subtitle,
    required this.isDark,
    required this.onToggleTheme,
    required this.themeMode,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final textTheme = Theme.of(context).textTheme;
    return Row(
      children: [
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(title, style: textTheme.headlineLarge?.copyWith(fontWeight: FontWeight.bold, color: isDark ? Colors.white : Colors.black87)),
            const SizedBox(height: 4),
            Text(subtitle, style: textTheme.bodyMedium?.copyWith(color: isDark ? Colors.white70 : Colors.black54)),
          ]),
        ),
        IconButton(
          onPressed: onToggleTheme,
          tooltip: themeMode == ThemeMode.dark ? 'Switch to light' : 'Switch to dark',
          icon: Icon(themeMode == ThemeMode.dark ? Icons.light_mode_rounded : Icons.dark_mode_rounded, color: isDark ? Colors.white70 : Colors.black54),
        ),
      ],
    );
  }
}

/// Input card widget
class InputCard extends StatelessWidget {
  final TextEditingController controller;
  final String from;
  final String to;
  final VoidCallback onSwap;
  final VoidCallback micPressed;
  final bool isDark;

  const InputCard({
    Key? key,
    required this.controller,
    required this.from,
    required this.to,
    required this.onSwap,
    required this.micPressed,
    required this.isDark,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final hintStyle = TextStyle(color: isDark ? Colors.white38 : Colors.black38);
    return Column(
      children: [
        TextField(
          controller: controller,
          minLines: 3,
          maxLines: 8,
          style: TextStyle(color: isDark ? Colors.white : Colors.black87),
          decoration: InputDecoration.collapsed(
              hintText: 'Enter text to translate',
              hintStyle: hintStyle
          ),
        ),
        const SizedBox(height: 10),
        Row(
          children: [
            InkWell(
              onTap: onSwap,
              borderRadius: BorderRadius.circular(30),
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                decoration: BoxDecoration(
                  color: isDark ? Colors.white10 : Colors.grey.shade100,
                  borderRadius: BorderRadius.circular(30),
                ),
                child: Row(mainAxisSize: MainAxisSize.min, children: [
                  Text(from, style: TextStyle(fontWeight: FontWeight.w700, color: isDark ? Colors.white : Colors.black87)),
                  const SizedBox(width: 8),
                  const Icon(Icons.swap_horiz_rounded, size: 18),
                  const SizedBox(width: 8),
                  Text(to, style: TextStyle(fontWeight: FontWeight.w700, color: isDark ? Colors.white : Colors.black87)),
                ]),
              ),
            ),
            const SizedBox(width: 12),
            const Spacer(),
            Semantics(
              label: 'Microphone (visual only)',
              child: Material(
                color: Colors.transparent,
                child: InkWell(
                  borderRadius: BorderRadius.circular(999),
                  onTap: micPressed,
                  child: Container(
                    padding: const EdgeInsets.all(6),
                    decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: isDark ? Colors.white10 : Colors.grey.shade100
                    ),
                    child: const Icon(Icons.mic_none_rounded, size: 22),
                  ),
                ),
              ),
            ),
          ],
        )
      ],
    );
  }
}

/// Action row (translate + clear)
class ActionRow extends StatelessWidget {
  final bool loading;
  final VoidCallback onTranslate;
  final VoidCallback onClear;

  const ActionRow({Key? key, required this.loading, required this.onTranslate, required this.onClear}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Row(children: [
      Expanded(
        child: ElevatedButton.icon(
          onPressed: loading ? null : onTranslate,
          icon: loading
              ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
              : const Icon(Icons.translate_rounded),
          label: const Padding(padding: EdgeInsets.symmetric(vertical: 14.0), child: Text('Translate')),
          style: ElevatedButton.styleFrom(
              backgroundColor: _kPrimaryBlue,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
              elevation: 0
          ),
        ),
      ),
      const SizedBox(width: 12),
      OutlinedButton(
        onPressed: onClear,
        style: OutlinedButton.styleFrom(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        ),
        child: const Padding(
            padding: EdgeInsets.symmetric(horizontal: 12.0, vertical: 14),
            child: Icon(Icons.clear_rounded)
        ),
      ),
    ]);
  }
}

/// Feature section (camera left, others right)
class FeatureSection extends StatelessWidget {
  final bool isDark;
  final VoidCallback onCamera;
  final VoidCallback onConversation;
  final VoidCallback onLive;

  const FeatureSection({Key? key, required this.isDark, required this.onCamera, required this.onConversation, required this.onLive}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(builder: (ctx, constraints) {
      final maxWidth = constraints.maxWidth;
      final isWide = maxWidth > 600;

      return isWide
          ? Row(children: [
        Expanded(
          flex: 3,
          child: FeatureTile(
            title: 'Camera',
            icon: Icons.camera_alt_rounded,
            accent: _kPrimaryBlue,
            onTap: onCamera,
            isDark: isDark,
          ),
        ),
        const SizedBox(width: 16),
        Expanded(
          flex: 2,
          child: Column(children: [
            Expanded(
              child: FeatureTile(
                title: 'Conversation',
                icon: Icons.chat_bubble_rounded,
                accent: _kAccentGreen,
                onTap: onConversation,
                isDark: isDark,
              ),
            ),
            const SizedBox(height: 16),
            Expanded(
              child: FeatureTile(
                title: 'Live',
                icon: Icons.videocam_rounded,
                accent: _kAccentPurple,
                onTap: onLive,
                isDark: isDark,
              ),
            ),
          ]),
        ),
      ])
          : Column(children: [
        Expanded(
          child: FeatureTile(
            title: 'Camera',
            icon: Icons.camera_alt_rounded,
            accent: _kPrimaryBlue,
            onTap: onCamera,
            isDark: isDark,
          ),
        ),
        const SizedBox(height: 16),
        Row(children: [
          Expanded(
            child: FeatureTile(
              title: 'Conversation',
              icon: Icons.chat_bubble_rounded,
              accent: _kAccentGreen,
              onTap: onConversation,
              isDark: isDark,
            ),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: FeatureTile(
              title: 'Live',
              icon: Icons.videocam_rounded,
              accent: _kAccentPurple,
              onTap: onLive,
              isDark: isDark,
            ),
          ),
        ]),
      ]);
    });
  }
}

/// Feature tile (reusable)
class FeatureTile extends StatelessWidget {
  final String title;
  final IconData icon;
  final Color accent;
  final VoidCallback onTap;
  final bool isDark;

  const FeatureTile({Key? key, required this.title, required this.icon, required this.accent, required this.onTap, required this.isDark}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      label: title,
      child: Material(
        color: Colors.transparent,
        child: InkWell(
          onTap: onTap,
          borderRadius: BorderRadius.circular(14),
          child: Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: isDark ? const Color(0xFF071024) : Colors.white,
              borderRadius: BorderRadius.circular(14),
              border: Border.all(color: isDark ? Colors.white10 : Colors.black12),
            ),
            child: Row(children: [
              Container(
                width: 56,
                height: 56,
                decoration: BoxDecoration(
                    color: accent.withOpacity(0.14),
                    borderRadius: BorderRadius.circular(12)
                ),
                child: Icon(icon, color: accent, size: 28),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Text(title,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w600,
                        color: isDark ? Colors.white : Colors.black87
                    )
                ),
              ),
            ]),
          ),
        ),
      ),
    );
  }
}

/// Fake translator stub
Future<String> fakeTranslate(String text, String from, String to) async {
  await Future.delayed(const Duration(milliseconds: 380));
  final reversed = text.split(' ').reversed.join(' ');
  return '$reversed  ·  [$to]';
}